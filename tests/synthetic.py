"""Synthetic bodies with known real-world proportions for testing."""
from __future__ import annotations

from digital_tailor.landmarks import Body, BodyPoint, P


def make_body(height_cm: float = 175.0, shoulder_cm: float = 42.0,
              hip_cm: float = 34.0, px_height: float = 0.85) -> Body:
    """Front-view body whose pixel geometry encodes the given true sizes.

    The nose->heel span is px_height normalized units and represents
    93.5% of stature, matching the calibration model exactly, so tests can
    assert measurements against ground truth.
    """
    scale = (height_cm * 0.935) / px_height   # cm per unit
    u = lambda cm: cm / scale                 # cm -> normalized units
    top, cx = 0.05, 0.5
    nose_y = top
    heel_y = top + px_height
    shoulder_y = nose_y + u(height_cm * 0.13)
    hip_y = shoulder_y + u(height_cm * 0.30)
    knee_y = hip_y + u(height_cm * 0.245)
    ankle_y = heel_y - u(2.0)
    sw, hw = u(shoulder_cm) / 2, u(hip_cm) / 2
    return {
        BodyPoint.NOSE: P(cx, nose_y),
        BodyPoint.LEFT_SHOULDER: P(cx - sw, shoulder_y),
        BodyPoint.RIGHT_SHOULDER: P(cx + sw, shoulder_y),
        BodyPoint.LEFT_ELBOW: P(cx - sw - u(2), shoulder_y + u(height_cm * 0.17)),
        BodyPoint.RIGHT_ELBOW: P(cx + sw + u(2), shoulder_y + u(height_cm * 0.17)),
        BodyPoint.LEFT_WRIST: P(cx - sw - u(3), shoulder_y + u(height_cm * 0.33)),
        BodyPoint.RIGHT_WRIST: P(cx + sw + u(3), shoulder_y + u(height_cm * 0.33)),
        BodyPoint.LEFT_HIP: P(cx - hw, hip_y),
        BodyPoint.RIGHT_HIP: P(cx + hw, hip_y),
        BodyPoint.LEFT_KNEE: P(cx - hw, knee_y),
        BodyPoint.RIGHT_KNEE: P(cx + hw, knee_y),
        BodyPoint.LEFT_ANKLE: P(cx - hw, ankle_y),
        BodyPoint.RIGHT_ANKLE: P(cx + hw, ankle_y),
        BodyPoint.LEFT_HEEL: P(cx - hw, heel_y),
        BodyPoint.RIGHT_HEEL: P(cx + hw, heel_y),
    }
