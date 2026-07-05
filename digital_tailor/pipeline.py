"""End-to-end: photo bytes -> measurements -> size recommendation."""
from __future__ import annotations

from dataclasses import asdict

from .calibration import cm_per_unit
from .landmarks import Body
from .measurements import Measurements, measure
from .sizing import recommend


def analyze_bodies(front: Body, height_cm: float, side: Body | None = None) -> dict:
    scale = cm_per_unit(front, height_cm)
    depths = None
    if side is not None:
        from .vision import side_depths
        depths = side_depths(side, cm_per_unit(side, height_cm))
    m: Measurements = measure(front, height_cm, scale, depths)
    from .fit_model import get_model
    return {
        "measurements": m.as_dict(),
        "recommendations": [asdict(r) for r in recommend(m)],
        "fit_prediction": get_model().predict(m),
        "used_side_photo": side is not None,
    }


def analyze_images(front_bytes: bytes, height_cm: float, side_bytes: bytes | None = None) -> dict:
    import cv2
    import numpy as np

    from .vision import extract_body

    def decode(b: bytes):
        img = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Could not decode image.")
        return img

    front = extract_body(decode(front_bytes))
    side = extract_body(decode(side_bytes)) if side_bytes else None
    return analyze_bodies(front, height_cm, side)
