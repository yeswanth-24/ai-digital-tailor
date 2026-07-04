"""Pixel -> centimetre calibration.

Uses the subject's stated height: the vertical extent nose->heel covers a
known fraction of stature (the nose sits ~93.5% of body height in standard
anthropometry), giving cm-per-normalized-unit for that photo.
"""
from __future__ import annotations

from .landmarks import Body, BodyPoint

NOSE_HEIGHT_RATIO = 0.935  # nose height / stature


class CalibrationError(ValueError):
    pass


def cm_per_unit(body: Body, height_cm: float) -> float:
    """Scale factor mapping normalized image distance to centimetres."""
    if height_cm <= 50 or height_cm > 260:
        raise CalibrationError(f"Implausible height: {height_cm} cm")
    nose = body[BodyPoint.NOSE]
    heel_y = max(body[BodyPoint.LEFT_HEEL].y, body[BodyPoint.RIGHT_HEEL].y)
    extent = heel_y - nose.y
    if extent <= 0.05:
        raise CalibrationError("Subject not upright or not fully in frame.")
    return (height_cm * NOSE_HEIGHT_RATIO) / extent
