"""Study bundles: pack a study into one .socialeyes file, install it on another computer."""
import csv
import json
import zipfile

import pytest

from socialeyes import settings
from socialeyes.cli import main
from socialeyes.session import register
from socialeyes.study.bundle import BundleError, inspect, install, pack
from conftest import edit_file


@pytest.fixture
def ws(tmp_path, monkeypatch):
    monkeypatch.setenv("SOCIALEYES_SETTINGS", str(tmp_path / "settings.json"))
    monkeypatch.setattr(settings, "workspace", lambda: tmp_path / "ws")
    return tmp_path / "ws"


@pytest.fixture
def packed(example, ws):
    (example / "study.yaml.bak").write_text("old", encoding="utf-8")   # never packed
    (example / "notes.txt").write_text("to do", encoding="utf-8")      # packed, reported as not used
    return pack(example)


def test_pack_writes_a_checked_bundle(example, ws, packed):
    assert packed["path"] == str(ws / "bundles" / "example-v1.socialeyes")
    with zipfile.ZipFile(packed["path"]) as zf:
        m = json.loads(zf.read("bundle.json"))
        names = set(zf.namelist())
    assert m["study"]["id"] == "example" and m["package_sha256"] == packed["package_sha256"]
    assert "study/study.yaml" in names and "study/images/crit01_original.png" in names
    assert "study/study.yaml.bak" not in names and "study/make_placeholders.py" in names
    assert "notes.txt" in packed["not_used"] and "study.yaml" not in packed["not_used"]
    assert "comments.csv" not in packed["not_used"]          # read by the compiler, not the checklist
    with pytest.raises(BundleError, match="already exists"):
        pack(example)


def test_pack_refuses_a_study_with_errors(example, ws):
    (example / "images" / "fill01.png").unlink()
    with pytest.raises(BundleError, match="errors"):
        pack(example)
    assert not (ws / "bundles").exists() or not any((ws / "bundles").iterdir())


def test_install_new_then_again(ws, packed):
    r = install(packed["path"])
    dest = ws / "studies" / "example"
    assert r["state"] == "installed new" and r["identical"] is True and r["folder"] == str(dest)
    assert (dest / "study.yaml").is_file() and (dest / "notes.txt").is_file()
    assert inspect(packed["path"])["state"] == "installed"
    assert install(packed["path"])["state"] == "installed"     # nothing changes the second time
    with (ws / "study_installs.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1 and rows[0]["study_id"] == "example" and rows[0]["same_phone_package"] == "yes"
    assert not [p for p in (ws / "studies").iterdir() if p.name.startswith(".")]


def test_install_never_overwrites_and_replace_moves_the_old_study_aside(example, ws, packed):
    install(packed["path"])
    dest = ws / "studies" / "example"
    (dest / "my_edit.txt").write_text("keep me", encoding="utf-8")
    with pytest.raises(BundleError, match="Nothing was changed"):
        install(packed["path"])
    assert (dest / "my_edit.txt").is_file()

    r = install(packed["path"], replace=True)
    assert r["state"] == "replaced" and (dest / "study.yaml").is_file() and not (dest / "my_edit.txt").exists()
    moved = ws / "studies_replaced"
    (old,) = moved.iterdir()
    assert (old / "my_edit.txt").read_text(encoding="utf-8") == "keep me"


def test_replace_needs_a_higher_version_once_there_are_sessions(example, ws, packed, tmp_path):
    install(packed["path"])
    edit_file(ws / "studies" / "example" / "notes.txt", "to do", "changed")
    register.update(settings.data_dir("example") / register.REGISTER,
                    [{"participant_id": "P001", "session_uid": "u1", "started": "2026-12-01T10:00:00"}])
    with pytest.raises(BundleError, match="higher version"):
        install(packed["path"], replace=True)

    edit_file(example / "study.yaml", "version: 1", "version: 2")
    v2 = pack(example, tmp_path / "v2.socialeyes")
    assert install(v2["path"], replace=True)["state"] == "replaced"


def _tamper(src, dest, edit):
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dest, "w") as zout:
        for item in zin.infolist():
            data = zin.read(item)
            data = edit(item.filename, data)
            if data is not None:
                zout.writestr(item, data)
    return dest


def test_install_refuses_damaged_or_unsafe_bundles(ws, packed, tmp_path):
    changed = _tamper(packed["path"], tmp_path / "a.socialeyes",
                      lambda n, d: d + b"x" if n == "study/posts.csv" else d)
    with pytest.raises(BundleError, match="checksum"):
        install(changed)

    def escape(n, d):
        if n != "bundle.json":
            return d
        m = json.loads(d)
        m["files"]["../evil.txt"] = {"sha256": "0" * 64, "bytes": 1}
        return json.dumps(m).encode()
    with pytest.raises(BundleError, match="outside"):
        install(_tamper(packed["path"], tmp_path / "b.socialeyes", escape))

    with zipfile.ZipFile(tmp_path / "c.socialeyes", "w") as zf:
        zf.writestr("hello.txt", "hi")
    with pytest.raises(BundleError, match="isn't a SocialEyes"):
        install(tmp_path / "c.socialeyes")

    assert not (ws / "studies" / "example").exists()
    assert not (ws / "evil.txt").exists() and not (ws / "studies" / "evil.txt").exists()


def test_cli_pack_and_install(example, ws, tmp_path, capsys):
    out = tmp_path / "pilot.socialeyes"
    assert main(["pack", str(example), "-o", str(out)]) == 0
    assert out.is_file()
    assert main(["install", str(out)]) == 0
    text = capsys.readouterr().out
    assert "Installed" in text and "exactly the phone package" in text
    assert main(["install", str(out)]) == 0
    assert "Already installed" in capsys.readouterr().out
