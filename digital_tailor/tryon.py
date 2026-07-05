"""Virtual try-on preview (2D).

Warps a procedurally drawn garment (t-shirt) onto the subject's front photo
using their pose landmarks: the shirt polygon is anchored to shoulders and
hips, tinted with the requested colour, and alpha-blended. Pure-geometry
polygon construction is separated from OpenCV drawing so it unit-tests
without images.
"""
from __future__ import annotations

from .landmarks import Body, BodyPoint, P


def shirt_polygon(body: Body, ease: float = 1.30, drop: float = 0.06) -> list[tuple[float, float]]:
    """T-shirt outline in normalized image coords, widened by `ease`
    (garment is looser than the body) and extended `drop` below the hips."""
    ls, rs = body[BodyPoint.LEFT_SHOULDER], body[BodyPoint.RIGHT_SHOULDER]
    lh, rh = body[BodyPoint.LEFT_HIP], body[BodyPoint.RIGHT_HIP]
    cx = (ls.x + rs.x) / 2
    half_sh = abs(rs.x - ls.x) / 2 * ease
    half_hip = abs(rh.x - lh.x) / 2 * ease * 1.15
    y_neck = min(ls.y, rs.y) - 0.02
    y_hem = max(lh.y, rh.y) + drop
    le, re = body[BodyPoint.LEFT_ELBOW], body[BodyPoint.RIGHT_ELBOW]
    y_sleeve = (y_neck + le.y) / 2
    return [
        (cx - half_sh, y_neck),                     # left shoulder
        (min(le.x, cx - half_sh) - 0.015, y_sleeve),  # left sleeve tip
        (cx - half_sh * 0.92, y_sleeve + 0.02),     # left underarm
        (cx - half_hip, y_hem),                     # left hem
        (cx + half_hip, y_hem),                     # right hem
        (cx + half_sh * 0.92, y_sleeve + 0.02),     # right underarm
        (max(re.x, cx + half_sh) + 0.015, y_sleeve),  # right sleeve tip
        (cx + half_sh, y_neck),                     # right shoulder
    ]


def render_tryon(image_bgr, body: Body, color_bgr: tuple[int, int, int] = (140, 60, 20),
                 alpha: float = 0.55, ease: float = 1.30):
    """Blend the garment onto a copy of the photo; returns the new image."""
    import cv2
    import numpy as np

    h, w = image_bgr.shape[:2]
    pts = np.array([(int(x * w), int(y * h)) for x, y in shirt_polygon(body, ease)], np.int32)
    overlay = image_bgr.copy()
    cv2.fillPoly(overlay, [pts], color_bgr)
    cv2.polylines(overlay, [pts], True, tuple(int(c * 0.6) for c in color_bgr), 2)
    return cv2.addWeighted(overlay, alpha, image_bgr, 1 - alpha, 0)
