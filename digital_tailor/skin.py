"""Skin-tone estimation from the subject's photo.

Samples a patch between the nose and shoulder midpoint (face/neck region,
reliably skin in a front photo), then takes a channel-wise median so
shadows, glasses, or stray background pixels don't skew the estimate.
Works on raw numpy arrays; no OpenCV dependency in the math.
"""
from __future__ import annotations

import numpy as np

from .landmarks import Body, BodyPoint


def _patch(image: np.ndarray, cx: float, cy: float, half: int) -> np.ndarray:
    h, w = image.shape[:2]
    x, y = int(cx * w), int(cy * h)
    x0, x1 = max(x - half, 0), min(x + half, w)
    y0, y1 = max(y - half, 0), min(y + half, h)
    return image[y0:y1, x0:x1].reshape(-1, image.shape[2])


def sample_skin_tone(image_bgr: np.ndarray, body: Body) -> tuple[float, float, float]:
    """Median skin colour as (r, g, b) in 0..1, sampled from face/neck patches."""
    nose = body[BodyPoint.NOSE]
    ls, rs = body[BodyPoint.LEFT_SHOULDER], body[BodyPoint.RIGHT_SHOULDER]
    neck_x, neck_y = (ls.x + rs.x) / 2, (ls.y + rs.y) / 2
    half = max(image_bgr.shape[0] // 60, 4)
    samples = np.vstack([
        _patch(image_bgr, nose.x, nose.y + 0.02, half),          # lower face
        _patch(image_bgr, (nose.x + neck_x) / 2,
               (nose.y + neck_y) / 2, half),                      # neck
    ])
    b, g, r = np.median(samples, axis=0)
    return (float(r) / 255.0, float(g) / 255.0, float(b) / 255.0)
