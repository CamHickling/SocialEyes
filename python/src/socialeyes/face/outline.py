"""Click-to-outline for the AOI editor: click on a thing in a post image and get its outline.

Two ways, both on this computer (nothing is uploaded):

- MobileSAM (Segment Anything, the small version) through ONNX Runtime. Its two model files
  (45 MB) are downloaded the first time; the image is encoded once (about a second), then each
  click takes a few hundredths of a second. It gives three outlines per click, from a part to the
  whole thing (a sleeve, the shirt, the person), and takes more clicks to refine: clicks on the
  thing add to it, clicks marked "not this" take away.
- MediaPipe's interactive segmenter (magic_touch, in the installer) when SAM can't be downloaded
  or ONNX Runtime is missing: one outline per click, for the thing under the click.

Outlines are polygons in image pixels (``mask_polygon``), ready to keep as AOIs. Three settings
shape them, none of which runs the model again (``recut``):

- edge tightness: where the outline's edge is cut from the model's scores (tighter keeps only what
  the model is sure of, looser takes in more of the uncertain edge)
- detail: how far the polygon may stray from that edge (1 px by default; the automatic AOIs use a
  coarser 0.4% of the outline's length)
- with SAM, each click refines the outline chosen before it: that outline goes back into SAM with
  the clicks, as in SAM's own interactive use

``merge`` adds an outline to an AOI already drawn, or cuts it out, so an AOI can be built from
several small, sure outlines.
"""
from __future__ import annotations

from typing import Optional

import numpy as np

from .body_aois import mask_polygon
from .model_files import available, ensure, quiet_native_stderr

SAM_ENCODER = "mobile_sam_image_encoder.onnx"
SAM_DECODER = "sam_mask_decoder_multi.onnx"
SAM_SIDE = 1024      # the encoder's input: the image scaled to this on its longest side
TIGHTNESS_MIN, TIGHTNESS_MAX = -6.0, 6.0   # the edge tightness slider's ends (SAM: log-odds)
DETAIL_PX = 1.0      # how far an outline's polygon may stray from the edge (image pixels)
MIN_PART = 0.01      # pieces of an outline smaller than this share of its largest piece are dropped


class Outliner:
    """Outlines for clicks on one image at a time; the image's encoding is kept between clicks."""

    def __init__(self, prefer: str = "sam"):
        self.backend: Optional[str] = None
        self.why_not_sam: Optional[str] = None
        self._key = None
        self._rgb: Optional[np.ndarray] = None
        self._emb = None
        self._sam = None
        self._mp = None
        self._last: list[dict] = []   # what the model gave for the last clicks, one entry per outline
        if prefer == "sam":
            try:
                self._load_sam()
                self.backend = "sam"
            except Exception as e:  # no internet for the download, no onnxruntime: use MediaPipe
                self.why_not_sam = str(e)
        if self.backend is None:
            self._load_mediapipe()
            self.backend = "mediapipe"

    @staticmethod
    def sam_ready() -> bool:
        """SAM can start without downloading anything."""
        return available(SAM_ENCODER) and available(SAM_DECODER)

    def _load_sam(self) -> None:
        import onnxruntime as ort

        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        enc, dec = ensure(SAM_ENCODER), ensure(SAM_DECODER)
        self._sam = (ort.InferenceSession(str(enc), opts, providers=["CPUExecutionProvider"]),
                     ort.InferenceSession(str(dec), opts, providers=["CPUExecutionProvider"]))

    def _load_mediapipe(self) -> None:
        from mediapipe.tasks.python import BaseOptions, vision

        with quiet_native_stderr():
            self._mp = vision.InteractiveSegmenter.create_from_options(vision.InteractiveSegmenterOptions(
                base_options=BaseOptions(model_asset_path=str(ensure("magic_touch.tflite"))),
                output_confidence_masks=True))

    def close(self) -> None:
        if self._mp is not None:
            self._mp.close()
            self._mp = None

    def set_image(self, rgb: np.ndarray, key=None) -> None:
        """The image the next clicks are on (RGB, uint8); ``key`` skips re-encoding the same image."""
        if key is not None and key == self._key:
            return
        self._key, self._rgb, self._emb, self._last = key, np.ascontiguousarray(rgb[:, :, :3]), None, []
        if self.backend == "sam":
            import cv2

            h, w = self._rgb.shape[:2]
            s = SAM_SIDE / max(h, w)
            small = cv2.resize(self._rgb, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
            self._emb = self._sam[0].run(None, {"input_image": small.astype(np.float32)})[0]

    # ---------------------------------------------------------------- running the model

    def _run(self, pts: list, prev: Optional[int]) -> None:
        """Runs the model for the clicks and keeps what it gave in ``self._last`` (one entry per
        possible outline): the outlines are cut from it at any edge tightness without running
        the model again."""
        if self.backend == "sam":
            self._run_sam(pts, prev)
        else:
            self._run_mp(pts)

    def _run_sam(self, pts: list, prev: Optional[int]) -> None:
        h, w = self._rgb.shape[:2]
        s = SAM_SIDE / max(h, w)
        coords = np.array([[[x * s, y * s] for x, y, _ in pts] + [[0.0, 0.0]]], np.float32)
        labels = np.array([[1.0 if k else 0.0 for _, _, k in pts] + [-1.0]], np.float32)   # -1: padding
        # the outline chosen before this click goes back in, so the click refines it (SAM's own
        # interactive loop) instead of SAM guessing again from all the clicks
        mask_input, has_mask = np.zeros((1, 1, 256, 256), np.float32), np.zeros(1, np.float32)
        if prev is not None and 0 <= prev < len(self._last) and self._last[prev].get("low") is not None:
            mask_input, has_mask = self._last[prev]["low"], np.ones(1, np.float32)
        masks, iou, low = self._sam[1].run(None, {
            "image_embeddings": self._emb, "point_coords": coords, "point_labels": labels,
            "mask_input": mask_input, "has_mask_input": has_mask, "orig_im_size": np.array([h, w], np.float32)})
        # 0 is the single best guess (better for several clicks), 1-3 go from a part to the whole
        order = [0, 1, 2, 3] if len(pts) > 1 else [1, 2, 3, 0]
        self._last = [{"logits": masks[0, i], "low": np.ascontiguousarray(low[0:1, i:i + 1]), "score": float(iou[0, i])}
                      for i in order]

    def _run_mp(self, pts: list) -> None:
        import mediapipe as mp
        from mediapipe.tasks.python.components.containers import keypoint
        from mediapipe.tasks.python.vision import InteractiveSegmenterRegionOfInterest as ROI

        h, w = self._rgb.shape[:2]
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=self._rgb)
        clicks = []
        for x, y, keep in sorted(pts, key=lambda p: not p[2]):   # the clicks on it first, then "not this"
            roi = ROI(format=ROI.Format.KEYPOINT, keypoint=keypoint.NormalizedKeypoint(x / w, y / h))
            clicks.append((self._mp.segment(image, roi).confidence_masks[0].numpy_view().copy(), keep))
        self._last = [{"clicks": clicks, "score": 1.0}]

    def _mask(self, slot: int, tightness: float = 0.0) -> np.ndarray:
        """Outline ``slot`` of the last clicks as a mask, cut at the edge tightness: 0 is the
        model's own edge, above 0 keeps only what it is surer of (tighter), below 0 takes in
        more of the uncertain edge (looser); TIGHTNESS_MIN..TIGHTNESS_MAX."""
        t = float(np.clip(tightness, TIGHTNESS_MIN, TIGHTNESS_MAX))
        e = self._last[slot]
        if "logits" in e:
            return e["logits"] > t                                   # SAM: its scores are log-odds
        thr = 0.5 + 0.45 * t / TIGHTNESS_MAX                         # MediaPipe: a probability, 0.05..0.95
        out = np.zeros(self._rgb.shape[:2], bool)
        for conf, keep in e["clicks"]:
            m = conf > thr
            out = out | m if keep else out & ~m
        return out

    def masks(self, points: list, prev: Optional[int] = None, tightness: float = 0.0) -> list[tuple[np.ndarray, float]]:
        """[(mask, score)] for clicks [(x, y, keep)] (keep False: "not this"); best first."""
        if self._rgb is None:
            raise RuntimeError("no image set")
        pts = [(float(x), float(y), bool(k)) for x, y, k in points]
        if not any(k for _, _, k in pts):
            self._last = []
            return []
        self._run(pts, prev)
        return [(self._mask(i, tightness), e["score"]) for i, e in enumerate(self._last)]

    # ---------------------------------------------------------------- outlines

    def outline(self, points: list, max_outlines: int = 3, prev: Optional[int] = None, tightness: float = 0.0,
                detail_px: Optional[float] = DETAIL_PX) -> list[dict]:
        """Up to ``max_outlines`` different outlines for the clicks, best first:
        [{polygon: [[x, y], ...], score, area, slot}] in image pixels.

        ``prev``: the slot of the outline chosen before the last click, which SAM then refines.
        ``tightness``: the edge (see ``_mask``). ``detail_px``: how far the polygon may stray from
        the outline's edge (mask_polygon)."""
        self.masks(points, prev, tightness)
        return self.recut(tightness, detail_px, max_outlines)

    def recut(self, tightness: float = 0.0, detail_px: Optional[float] = DETAIL_PX, max_outlines: int = 3) -> list[dict]:
        """The last clicks' outlines again at another edge tightness or detail, without running the model."""
        found, kept = [], []
        for slot, e in enumerate(self._last):
            mask = self._mask(slot, tightness)
            if not mask.any() or any(_iou(mask, k) > 0.92 for k in kept):
                continue
            poly = mask_polygon(mask, min_part=MIN_PART, detail_px=detail_px)
            if poly is None:
                continue
            kept.append(mask)
            found.append({"polygon": np.round(poly, 1).tolist(), "score": round(e["score"], 3),
                          "area": int(mask.sum()), "slot": slot})
            if len(found) == max_outlines:
                break
        return found

    def merge(self, polygon: list, slot: int, mode: str = "add", tightness: float = 0.0,
              detail_px: Optional[float] = DETAIL_PX) -> Optional[list]:
        """An AOI's polygon with outline ``slot`` of the last clicks added to it (mode "add") or cut
        out of it ("remove"); None when nothing is left."""
        if mode not in ("add", "remove"):
            raise ValueError(f"mode must be add or remove, not {mode!r}")
        if not 0 <= slot < len(self._last):
            raise ValueError("that outline is gone; click again")
        h, w = self._rgb.shape[:2]
        base = polygon_mask(polygon, (h, w))
        m = self._mask(slot, tightness)
        out = base | m if mode == "add" else base & ~m
        poly = mask_polygon(out, min_part=MIN_PART, detail_px=detail_px) if out.any() else None
        return None if poly is None else np.round(poly, 1).tolist()


def polygon_mask(polygon, shape: tuple[int, int]) -> np.ndarray:
    """A polygon (it may be rings joined by seams) as a mask of ``shape`` (h, w), even-odd filled."""
    import cv2

    from ..study.aoi import polygon_rings

    out = np.zeros(shape, np.uint8)
    for r in polygon_rings(np.asarray(polygon, float)):
        if len(r) < 3:
            continue
        one = np.zeros(shape, np.uint8)
        cv2.fillPoly(one, [np.round(r * 16).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=4)
        out ^= one
    return out.astype(bool)


def _iou(a: np.ndarray, b: np.ndarray) -> float:
    union = np.logical_or(a, b).sum()
    return float(np.logical_and(a, b).sum() / union) if union else 1.0
