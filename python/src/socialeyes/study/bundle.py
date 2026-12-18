"""Study bundles: one .socialeyes file that carries a finished study to another computer (a pilot
lab's laptop), where it is installed into the studies folder ready to load onto the phone.

    socialeyes pack studies/pilot1            -> bundles/pilot1-v1.socialeyes
    socialeyes install pilot1-v1.socialeyes   -> studies/pilot1

A bundle is a zip file:

    bundle.json     what it holds: the study's id, title and version, the SHA-256 and size of
                    every file, and the package hash of the phone package it compiles to
    study/...       the study folder (study.yaml, CSVs, images, AOIs, ...)

Packing refuses a study with errors, and checks its own result: the packed copy is unpacked and
compiled, and must give the same phone package as the study folder. Installing checks every file
against bundle.json, refuses paths that would leave the study folder, never writes over a study,
and only replaces an older one when asked: the old folder is moved to studies_replaced/, not
deleted. Every install is noted in study_installs.csv.

When the installing computer runs the same SocialEyes version, the installed study is compiled and
its package hash compared with the one in bundle.json: equal means the phone gets exactly the
study that was packed.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Optional

import yaml

from .. import __version__

SUFFIX = ".socialeyes"
MANIFEST = "bundle.json"
PREFIX = "study/"
FORMAT = "socialeyes-study-bundle"
FORMAT_VERSION = 1
STUDY_FILE = "study.yaml"
REPLACED_DIR = "studies_replaced"
INSTALL_LOG = "study_installs.csv"
ID = re.compile(r"[A-Za-z0-9_-]+")

# never packed: editor leftovers and system files, not part of any study
_SKIP_NAMES = {"Thumbs.db", "desktop.ini", ".DS_Store", "study.yaml.bak"}
_SKIP_SUFFIXES = {".bak", ".tmp", ".pyc", SUFFIX}
_STORED = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".mov", ".webm"}  # already compressed
_CHUNK = 1 << 20


class BundleError(ValueError):
    """Something about a bundle the user should be told in plain words."""


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(_CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def _study_yaml(folder: Path) -> dict:
    try:
        data = yaml.safe_load((folder / STUDY_FILE).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as e:
        raise BundleError(f"Couldn't read {folder / STUDY_FILE}: {e}") from e
    return data if isinstance(data, dict) else {}


def _study_folder(study: Path | str) -> Path:
    path = Path(study)
    folder = path.parent if path.is_file() else path
    if not (folder / STUDY_FILE).is_file():
        raise BundleError(f"{folder} has no study.yaml. Choose the folder that contains it.")
    return folder


def study_files(folder: Path) -> list[str]:
    """The files of a study folder that go into its bundle (relative, with /)."""
    out = []
    for path in folder.rglob("*"):
        rel = path.relative_to(folder)
        if path.is_symlink() or not path.is_file():
            continue
        if any(part.startswith(".") or part == "__pycache__" for part in rel.parts):
            continue
        if path.name in _SKIP_NAMES or path.suffix.lower() in _SKIP_SUFFIXES:
            continue
        out.append(rel.as_posix())
    return sorted(out)


def _used_files(folder: Path) -> set[str]:
    """study.yaml, its CSVs and every file they name (found or not)."""
    from ..desktop.studies import content_checklist

    c = content_checklist(folder)
    raw = _study_yaml(folder)
    # The compiler reads comments and captions too, though the checklist lists no files of theirs.
    extra = {str(raw.get(k) or f"{k}.csv").replace("\\", "/") for k in ("comments", "captions")}
    return ({STUDY_FILE} | {t["file"] for t in c["tables"]} | {i["file"] for i in c["items"]}
            | extra)


def _compile_hash(folder: Path, work: Path) -> str:
    from .compiler import StudyError, compile_study, package_hash

    try:
        out, _ = compile_study(folder, work)
    except StudyError as e:
        raise BundleError("The study has errors:\n" + "\n".join(f"  - {x}" for x in e.args[0])) from e
    return package_hash(out)


def default_bundle_path(folder: Path | str) -> Path:
    """<workspace>/bundles/<study id>-v<version>.socialeyes"""
    from .. import settings

    folder = _study_folder(folder)
    raw = _study_yaml(folder)
    return settings.workspace() / "bundles" / f"{raw.get('id') or folder.name}-v{raw.get('version', 1)}{SUFFIX}"


# ------------------------------------------------------------------------------------------ pack

def pack(study: Path | str, out: Path | str | None = None) -> dict:
    """Write the study's bundle and check it. Never writes over an existing file.

    Returns {path, id, title, version, files, bytes, package_sha256, warnings, not_used}:
    ``not_used`` are files in the folder that the study doesn't name (packed all the same, so
    nothing is lost, but worth a look before the bundle goes to another lab).
    """
    from .compiler import check_study

    folder = _study_folder(study)
    b, rep = check_study(folder)
    if b is None:
        raise BundleError("The study has errors, so it can't be packed:\n"
                          + "\n".join(f"  - {e}" for e in rep.errors))
    out = Path(out) if out else default_bundle_path(folder)
    if out.suffix != SUFFIX:
        out = out.with_name(out.name + SUFFIX)
    if out.exists():
        raise BundleError(f"{out} already exists. Choose another name, or move it away first.")

    rels = study_files(folder)
    files = {rel: {"sha256": _sha256(folder / rel), "bytes": (folder / rel).stat().st_size} for rel in rels}
    work = Path(tempfile.mkdtemp(prefix="socialeyes-pack-"))
    tmp = out.with_name(out.name + ".tmp")
    try:
        manifest = {
            "format": FORMAT,
            "format_version": FORMAT_VERSION,
            "socialeyes_version": __version__,
            "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "study": {"id": b.study.id, "title": b.study.title, "version": b.study.version},
            "package_sha256": _compile_hash(folder, work / "original"),
            "files": files,
        }
        out.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(tmp, "w") as zf:
            zf.writestr(MANIFEST, json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                        compress_type=zipfile.ZIP_DEFLATED)
            for rel in rels:
                kind = zipfile.ZIP_STORED if Path(rel).suffix.lower() in _STORED else zipfile.ZIP_DEFLATED
                zf.write(folder / rel, PREFIX + rel, compress_type=kind)

        # the check: unpack what was written, as an install would, and compile it
        with zipfile.ZipFile(tmp) as zf:
            _extract(zf, read_manifest(zf), work / "unpacked")
        if _compile_hash(work / "unpacked", work / "repacked") != manifest["package_sha256"]:
            raise BundleError("The packed copy doesn't compile to the same phone package as the study folder; "
                              "nothing was written.")
        os.replace(tmp, out)
    finally:
        tmp.unlink(missing_ok=True)
        shutil.rmtree(work, ignore_errors=True)

    used = _used_files(folder)
    return {
        "path": str(out), "id": b.study.id, "title": b.study.title, "version": b.study.version,
        "files": len(rels), "bytes": out.stat().st_size, "package_sha256": manifest["package_sha256"],
        "warnings": rep.warnings, "not_used": [r for r in rels if r not in used],
    }


# --------------------------------------------------------------------------------------- reading

def _safe_rel(rel: str) -> PurePosixPath:
    p = PurePosixPath(rel)
    if (not rel or "\\" in rel or ":" in rel or p.is_absolute()
            or any(part in ("", ".", "..") for part in rel.split("/"))):
        raise BundleError(f"The bundle names a file outside its study ({rel!r}); it was not installed.")
    return p


def read_manifest(zf: zipfile.ZipFile) -> dict:
    try:
        m = json.loads(zf.read(MANIFEST).decode("utf-8"))
    except KeyError:
        raise BundleError("This isn't a SocialEyes study bundle (it has no bundle.json).") from None
    except (ValueError, UnicodeDecodeError) as e:
        raise BundleError(f"The bundle's bundle.json can't be read: {e}") from e
    if not isinstance(m, dict) or m.get("format") != FORMAT:
        raise BundleError("This isn't a SocialEyes study bundle.")
    if not isinstance(m.get("format_version"), int) or m["format_version"] > FORMAT_VERSION:
        raise BundleError(f"This bundle was made by a newer SocialEyes ({m.get('socialeyes_version')}); "
                          "update SocialEyes on this computer to install it.")
    s, files = m.get("study"), m.get("files")
    if not isinstance(s, dict) or not ID.fullmatch(str(s.get("id") or "")) or not isinstance(files, dict):
        raise BundleError("The bundle's bundle.json is incomplete.")
    if STUDY_FILE not in files:
        raise BundleError("The bundle has no study.yaml.")
    for rel, info in files.items():
        _safe_rel(rel)
        if not isinstance(info, dict) or not isinstance(info.get("bytes"), int) or not isinstance(info.get("sha256"), str):
            raise BundleError(f"The bundle's bundle.json is incomplete ({rel}).")
    members = {n for n in zf.namelist() if not n.endswith("/")}
    extra = members - {MANIFEST} - {PREFIX + r for r in files}
    if extra:
        raise BundleError("The bundle holds files bundle.json doesn't list: " + ", ".join(sorted(extra)[:5]))
    return m


def _extract(zf: zipfile.ZipFile, m: dict, dest: Path) -> None:
    """Write the bundle's study into ``dest`` (new), checking every file's size and SHA-256."""
    dest.mkdir(parents=True)
    for rel, info in m["files"].items():
        target = dest.joinpath(*_safe_rel(rel).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        h, n = hashlib.sha256(), 0
        try:
            src = zf.open(PREFIX + rel)
        except KeyError:
            raise BundleError(f"The bundle is missing {rel}; it may be damaged. Ask for a new copy.") from None
        with src, target.open("wb") as f:
            for block in iter(lambda: src.read(_CHUNK), b""):
                n += len(block)
                if n > info["bytes"]:
                    break
                h.update(block)
                f.write(block)
        if n != info["bytes"] or h.hexdigest() != info["sha256"]:
            raise BundleError(f"{rel} in the bundle doesn't match its checksum; the bundle may be damaged. "
                              "Ask for a new copy.")


def _open(path: Path | str) -> zipfile.ZipFile:
    path = Path(path)
    if not path.is_file():
        raise BundleError(f"{path} doesn't exist.")
    try:
        return zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        raise BundleError(f"{path.name} isn't a SocialEyes study bundle (or it is damaged).") from None


def _same_files(folder: Path, files: dict) -> bool:
    if study_files(folder) != sorted(files):
        return False
    return all((folder / rel).stat().st_size == info["bytes"] and _sha256(folder / rel) == info["sha256"]
               for rel, info in files.items())


def inspect(path: Path | str, root: Path | str | None = None) -> dict:
    """What installing the bundle would do, without doing it.

    ``state``: "new" (no study with its id here), "installed" (the same files are already here)
    or "exists" (a different study folder of that id is here: installing would replace it).
    """
    from .. import settings
    from ..desktop.studyfolder import sessions_of

    root = Path(root) if root else settings.studies_dir()
    with _open(path) as zf:
        m = read_manifest(zf)
    s = m["study"]
    dest = root / s["id"]
    info = {
        "bundle": str(path), "id": s["id"], "title": s.get("title") or "", "version": s.get("version", 1),
        "created": m.get("created"), "socialeyes_version": m.get("socialeyes_version"),
        "files": len(m["files"]), "bytes": sum(f["bytes"] for f in m["files"].values()),
        "folder": str(dest), "state": "new", "existing_version": None, "existing_sessions": 0,
    }
    if dest.exists():
        if (dest / STUDY_FILE).is_file() and _same_files(dest, m["files"]):
            info["state"] = "installed"
        else:
            info["state"] = "exists"
            if (dest / STUDY_FILE).is_file():
                info["existing_version"] = _study_yaml(dest).get("version", 1)
                info["existing_sessions"] = len(sessions_of(dest))
    return info


# --------------------------------------------------------------------------------------- install

def _log(root: Path, row: dict) -> None:
    path = root.parent / INSTALL_LOG
    new = not path.is_file()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)


def install(path: Path | str, root: Path | str | None = None, replace: bool = False) -> dict:
    """Install the bundle as <studies folder>/<study id>.

    A different study already there is only replaced with ``replace``, and then moved to
    studies_replaced/<id>-v<version>-<time> (never deleted). A study that already has sessions is
    only replaced by a higher version. Returns {folder, id, title, version, state, replaced,
    identical, warnings}; ``identical`` is True/False when the package hash could be compared
    (same SocialEyes version as the packing computer), else None.
    """
    from .. import settings
    from .compiler import check_study

    root = Path(root) if root else settings.studies_dir()
    info = inspect(path, root)
    dest = Path(info["folder"])
    result = {k: info[k] for k in ("id", "title", "version")}
    result.update(folder=str(dest), replaced=None, identical=None, warnings=[])
    if info["state"] == "installed":
        return {**result, "state": "installed"}
    if info["state"] == "exists":
        if not replace:
            have = f" (version {info['existing_version']})" if info["existing_version"] is not None else ""
            raise BundleError(f"{dest} already holds a different study{have}. Nothing was changed. Install with "
                              f"replace to move it to {REPLACED_DIR}/ and put version {info['version']} in its place.")
        if info["existing_sessions"] and not int(info["version"]) > int(info["existing_version"] or 0):
            raise BundleError(f"The study here has {info['existing_sessions']} session(s) on version "
                              f"{info['existing_version']}; the bundle is version {info['version']}. Only a higher "
                              "version can replace a study that has collected data. Nothing was changed.")

    root.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".installing-", dir=root))
    work = Path(tempfile.mkdtemp(prefix="socialeyes-install-"))
    try:
        with _open(path) as zf:
            m = read_manifest(zf)
            _extract(zf, m, staging / "study")
        got = str(_study_yaml(staging / "study").get("id") or "")
        if got != info["id"]:
            raise BundleError(f"The bundle's study.yaml has id {got!r}, but bundle.json says {info['id']!r}.")
        b, rep = check_study(staging / "study")
        if b is None:
            raise BundleError("The bundled study has errors here, so it was not installed:\n"
                              + "\n".join(f"  - {e}" for e in rep.errors))
        result["warnings"] = rep.warnings
        if m.get("socialeyes_version") == __version__ and m.get("package_sha256"):
            result["identical"] = _compile_hash(staging / "study", work / "build") == m["package_sha256"]

        if info["state"] == "exists":
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            moved = root.parent / REPLACED_DIR / f"{info['id']}-v{info['existing_version']}-{stamp}"
            moved.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dest), str(moved))
            result["replaced"] = str(moved)
        try:
            (staging / "study").rename(dest)
        except OSError:
            if result["replaced"]:
                shutil.move(result["replaced"], str(dest))  # put the old study back where it was
            raise
    finally:
        shutil.rmtree(staging, ignore_errors=True)  # only this install's own unpacked copy
        shutil.rmtree(work, ignore_errors=True)

    result["state"] = "replaced" if result["replaced"] else "installed new"
    _log(root, {
        "installed": datetime.now().astimezone().isoformat(timespec="seconds"),
        "study_id": info["id"], "version": info["version"], "bundle": Path(path).name,
        "bundle_sha256": _sha256(Path(path)), "bundle_created": info["created"] or "",
        "folder": str(dest), "replaced_moved_to": result["replaced"] or "",
        "same_phone_package": "" if result["identical"] is None else ("yes" if result["identical"] else "NO"),
    })
    return result
