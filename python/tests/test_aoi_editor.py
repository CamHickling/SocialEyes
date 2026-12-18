"""The AOI editor's files (desktop/aoi_editor.py) and click-to-outline (face/outline.py)."""
import json

import numpy as np
import pytest
from PIL import Image

from socialeyes.desktop import aoi_editor as E
from socialeyes.study.aoi import load_aoi_file
from socialeyes.study.compiler import check_study


def test_images_list_critical_posts_first_with_their_aoi_files(example):
    items = E.aoi_images(example)
    needed = [x for x in items if x["needed"]]
    assert needed and items[:len(needed)] == needed                     # the ones that need AOIs come first
    first = items[0]
    assert first["aoi_file"] == f"aois/{first['image'].split('/')[-1].rsplit('.', 1)[0]}.json"
    assert first["exists"] and first["names"]
    assert any(x["kind"] == "story" and not x["needed"] for x in items)


def test_save_writes_labelme_keeps_the_old_file_and_the_study_still_checks(example):
    image = E.aoi_images(example)[0]["image"]
    d = E.load(example, image)
    assert d["src"].startswith("data:image/png;base64,") and d["aois"]
    old = (example / E.load(example, image)["aoi_file"]).read_text(encoding="utf-8")
    aois = d["aois"] + [{"name": "shirt", "points": [[10, 10], [100, 10], [100, 9999], [10, 80]]}]
    r = E.save(example, image, aois)
    saved = json.loads((example / r["aoi_file"]).read_text(encoding="utf-8"))
    assert saved["shapes"][-1]["label"] == "shirt" and saved["imageWidth"] == d["width"]
    assert saved["shapes"][-1]["points"][2] == [100, d["height"]]         # kept inside the image
    assert load_aoi_file(example / r["aoi_file"]).names()[-1] == "shirt"
    kept = list((example / E.HISTORY).glob("*.json"))
    assert len(kept) == 1 and kept[0].read_text(encoding="utf-8") == old
    _, rep = check_study(example)
    assert not rep.errors


def test_save_refuses_unnamed_duplicate_or_too_small_aois(example):
    image = E.aoi_images(example)[0]["image"]
    sq = [[0, 0], [10, 0], [10, 10]]
    for bad, msg in [([{"name": " ", "points": sq}], "needs a name"),
                     ([{"name": "a", "points": sq}, {"name": "a", "points": sq}], "two AOIs are called"),
                     ([{"name": "a", "points": sq[:2]}], "at least 3 points")]:
        with pytest.raises(ValueError, match=msg):
            E.save(example, image, bad)
    assert not (example / E.HISTORY).exists()                             # nothing was touched


def test_aois_drawn_on_another_size_are_scaled(example):
    x = E.aoi_images(example)[0]
    with Image.open(example / x["image"]) as im:
        w, h = im.size
    (example / x["aoi_file"]).write_text(json.dumps(
        {"width": w * 2, "height": h * 2, "aois": [{"name": "face", "rect": [0, 0, w, h]}]}), encoding="utf-8")
    d = E.load(example, x["image"])
    assert "scaled" in d["note"] and max(p[0] for p in d["aois"][0]["points"]) == pytest.approx(w / 2)


def _picture():
    """A dark square on a light background."""
    img = np.full((300, 240, 3), 230, np.uint8)
    img[100:200, 70:170] = (40, 60, 160)
    return img


@pytest.mark.parametrize("backend", ["sam", "mediapipe"])
def test_a_click_outlines_the_thing_under_it(backend):
    from socialeyes.face.outline import Outliner

    if backend == "sam" and not Outliner.sam_ready():
        pytest.skip("MobileSAM isn't downloaded here")
    try:
        o = Outliner(prefer=backend)
    except ImportError:
        pytest.skip("mediapipe isn't installed")
    assert o.backend == backend
    o.set_image(_picture(), "square")
    found = o.outline([(120, 150, True)])
    assert found
    xs = [p[0] for p in found[0]["polygon"]]
    ys = [p[1] for p in found[0]["polygon"]]
    assert min(xs) == pytest.approx(70, abs=6) and max(xs) == pytest.approx(170, abs=6)
    assert min(ys) == pytest.approx(100, abs=6) and max(ys) == pytest.approx(200, abs=6)
    assert o.outline([(120, 150, False)]) == []                           # only "not this": nothing
    o.close()


def test_padding_is_saved_with_the_exact_outline_and_read_back(example):
    image = E.aoi_images(example)[0]["image"]
    d = E.load(example, image)
    assert d["post_width_mm"] > 0 and all(a["padding_mm"] == 0 for a in d["aois"])
    aois = [dict(a, padding_mm=2.5 if i == 0 else 0) for i, a in enumerate(d["aois"])]
    r = E.save(example, image, aois)
    saved = json.loads((example / r["aoi_file"]).read_text(encoding="utf-8"))
    assert saved["shapes"][0]["padding_mm"] == 2.5 and saved["shapes"][0]["points"] == aois[0]["points"]
    s = load_aoi_file(example / r["aoi_file"])
    assert s.aois[0].padding_mm == 2.5 and s.aois[1].padding_mm == 0 and s.padded()
    assert E.load(example, image)["aois"][0]["padding_mm"] == 2.5
    sq = [[0, 0], [10, 0], [10, 10]]
    for bad in (-1, 99, "lots"):
        with pytest.raises(ValueError, match="padding"):
            E.save(example, image, [{"name": "a", "points": sq, "padding_mm": bad}])


def _two_squares():
    """Two dark squares far apart on a light background."""
    img = np.full((300, 300, 3), 230, np.uint8)
    img[40:120, 40:120] = (40, 60, 160)
    img[180:260, 170:250] = (40, 60, 160)
    return img


def _outliner(backend):
    from socialeyes.face.outline import Outliner

    if backend == "sam" and not Outliner.sam_ready():
        pytest.skip("MobileSAM isn't downloaded here")
    try:
        return Outliner(prefer=backend)
    except ImportError:
        pytest.skip("mediapipe isn't installed")


@pytest.mark.parametrize("backend", ["sam", "mediapipe"])
def test_tightness_and_detail_recut_the_outline_without_running_the_model(backend):
    o = _outliner(backend)
    o.set_image(_picture(), "square")
    first = o.outline([(120, 150, True)])
    assert first and all("slot" in c for c in first)
    o._run = None                                                         # recut must not run the model
    loose, tight = o.recut(tightness=-6)[0]["area"], o.recut(tightness=6)[0]["area"]
    assert loose >= first[0]["area"] >= tight and loose > tight
    fine, coarse = o.recut(detail_px=0.5)[0]["polygon"], o.recut(detail_px=8)[0]["polygon"]
    assert len(fine) >= len(coarse)
    o.close()


def test_a_second_click_refines_the_chosen_outline():
    o = _outliner("sam")
    o.set_image(_picture(), "square")
    first = o.outline([(120, 150, True)])
    seen = {}
    run = o._sam[1].run

    def spy(names, feed):
        seen.update(has=float(feed["has_mask_input"][0]), mask=feed["mask_input"].copy())
        return run(names, feed)

    o._sam = (o._sam[0], type("D", (), {"run": staticmethod(spy)})())
    again = o.outline([(120, 150, True), (100, 120, True)], prev=first[0]["slot"])
    assert seen["has"] == 1.0 and seen["mask"].any()                      # the chosen outline went back in
    assert again
    o.outline([(120, 150, True)])                                         # no prev: SAM starts afresh
    assert seen["has"] == 0.0
    o.close()


@pytest.mark.parametrize("backend", ["sam", "mediapipe"])
def test_an_outline_can_be_added_to_or_cut_from_an_aoi(backend):
    from socialeyes.study.aoi import AOI

    o = _outliner(backend)
    o.set_image(_two_squares(), "two")
    a = o.outline([(80, 80, True)])[0]
    b = o.outline([(210, 220, True)])[0]
    both = o.merge(a["polygon"], b["slot"], "add")
    aoi = AOI("x", np.asarray(both, float))
    assert aoi.contains(np.array([80.0, 210.0, 150.0]), np.array([80.0, 220.0, 150.0])).tolist() == [True, True, False]
    back = AOI("x", np.asarray(o.merge(both, b["slot"], "remove"), float))
    assert back.contains(np.array([80.0, 210.0]), np.array([80.0, 220.0])).tolist() == [True, False]
    assert o.merge(b["polygon"], b["slot"], "remove") is None             # nothing left
    with pytest.raises(ValueError):
        o.merge(a["polygon"], b["slot"], "swap")
    o.close()
