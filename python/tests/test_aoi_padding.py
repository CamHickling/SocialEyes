"""AOI padding (study/aoi.py): exact outlines plus a margin in mm on the screen, and polygons made
of rings joined by seams."""
import json

import numpy as np
import pytest

from socialeyes.face.body_aois import mask_polygon
from socialeyes.study.aoi import AOI, AOISet, aoiset_from_json, load_aoi_file, polygon_rings

SQUARE = np.array([[0, 0], [100, 0], [100, 100], [0, 100]], float)


def _two_parts():
    m = np.zeros((120, 200), bool)
    m[10:60, 10:60] = True
    m[60:110, 120:190] = True
    return mask_polygon(m, detail_px=1)


def test_seamed_polygons_split_back_into_their_rings():
    assert len(polygon_rings(SQUARE)) == 1 and len(polygon_rings(SQUARE)[0]) == 4
    rings = polygon_rings(_two_parts())
    assert len(rings) == 2 and sorted(len(r) for r in rings) == [4, 4]
    closed = np.vstack([SQUARE, SQUARE[:1]])                              # a repeated last point is dropped
    assert len(polygon_rings(closed)[0]) == 4


def test_padding_reaches_out_from_the_edge_but_not_along_seams():
    a = AOI("x", SQUARE, 2.0)
    x, y = np.array([50.0, 104.0, 107.0, -3.0]), np.array([50.0, 50.0, 50.0, -3.0])
    assert a.contains(x, y).tolist() == [True, False, False, False]
    # 2 mm at 3 image px per mm: 6 px all round (the corner point is 4.2 px away)
    assert a.contains_padded(x, y, 6.0).tolist() == [True, True, False, True]
    parts = AOI("legs", _two_parts(), 1.0)
    gap = (np.array([90.0]), np.array([60.0]))                            # between the parts, on the seam
    assert not parts.contains(*gap)[0] and not parts.contains_padded(*gap, 5.0)[0]


def test_padded_labels_keep_the_file_order_rule():
    face = AOI("face", np.array([[40, 0], [60, 0], [60, 20], [40, 20]], float), 1.0)
    body = AOI("body", SQUARE + [0, 30], 3.0)
    s = AOISet(200, 200, (face, body))
    x, y = np.array([50.0, 50.0, 50.0, 150.0]), np.array([10.0, 24.0, 28.0, 50.0])
    assert s.label_points(x, y).tolist() == ["face", "", "", ""]
    # 2 px per mm: face grows 2 px, body 6 px
    assert s.label_points_padded(x, y, 2.0).tolist() == ["face", "body", "body", ""]
    assert s.label_points_padded(x, y, 0.0).tolist() == s.label_points(x, y).tolist()


def test_padding_is_read_from_both_formats_and_kept_when_compiled(tmp_path):
    native = tmp_path / "n.json"
    native.write_text(json.dumps({"width": 200, "height": 200, "aois": [
        {"name": "a", "rect": [0, 0, 10, 10], "padding_mm": 3}, {"name": "b", "rect": [20, 20, 30, 30]}]}))
    s = load_aoi_file(native)
    assert [a.padding_mm for a in s.aois] == [3.0, 0.0]
    j = s.to_json()
    assert j["aois"][0]["padding_mm"] == 3 and "padding_mm" not in j["aois"][1]
    assert aoiset_from_json(j).aois[0].padding_mm == 3.0
    labelme = tmp_path / "l.json"
    labelme.write_text(json.dumps({"imageWidth": 200, "imageHeight": 200, "shapes": [
        {"label": "a", "points": [[0, 0], [10, 0], [10, 10]], "shape_type": "polygon", "padding_mm": 1.5}]}))
    assert load_aoi_file(labelme).aois[0].padding_mm == 1.5
    native.write_text(json.dumps({"width": 200, "height": 200, "aois": [{"name": "a", "rect": [0, 0, 1, 1], "padding_mm": 50}]}))
    with pytest.raises(ValueError, match="padding_mm"):
        load_aoi_file(native)


def test_export_gets_padded_columns_only_for_padded_aois(tmp_path):
    import pandas as pd

    from socialeyes.session.export import _gaze, aoi_names, gaze_columns

    (tmp_path / "aois").mkdir()
    (tmp_path / "study.json").write_text(json.dumps({"images": {"i1": {"aoi": "aois/i1.json"}, "i2": {"aoi": None}}}))
    (tmp_path / "aois" / "i1.json").write_text(json.dumps({"width": 10, "height": 10, "aois": [
        {"name": "face", "polygon": [[0, 0], [1, 0], [1, 1]], "padding_mm": 2},
        {"name": "legs", "polygon": [[0, 0], [1, 0], [1, 1]]}]}))
    names = aoi_names(tmp_path)
    assert names == ["face", "face_padded", "legs"]
    assert "gaze_face_padded_ms" in gaze_columns(names) and "gaze_legs_padded_ms" not in gaze_columns(names)
    fx = pd.DataFrame({"post_id": "p", "image_id": "i1", "element": "image", "duration_ms": [100.0, 50.0],
                       "t_start_ns": [10**9, 2 * 10**9], "aoi": ["face", ""], "aoi_padded": ["face", "face"]})
    g = _gaze(fx, "p", 0, names)
    assert g["gaze_face_ms"] == 100 and g["gaze_face_padded_ms"] == 150 and g["gaze_face_padded_first_s"] == 1.0
    old = _gaze(fx.drop(columns="aoi_padded"), "p", 0, names)             # fixations.csv from before padding
    assert old["gaze_face_ms"] == 100 and old["gaze_face_padded_ms"] is None
