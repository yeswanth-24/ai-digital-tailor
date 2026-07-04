"""Anthropometric measurements from calibrated front (+ optional side) views.

Linear measures come straight from landmark geometry. Circumferences (chest,
waist, hip) are estimated by modelling the torso cross-section as an ellipse:
the front view gives the width (2a), the side view gives the depth (2b), and
Ramanujan's approximation gives the perimeter. Without a side photo we fall
back to population depth/width ratios.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .landmarks import Body, BodyPoint, dist, midpoint

# population-average depth/width ratios used when no side photo is provided
FALLBACK_DEPTH_RATIO = {"chest": 0.72, "waist": 0.78, "hip": 0.80}
# landmark-to-soft-tissue width factors, calibrated so that an average
# adult build (42 cm shoulder landmarks, 34 cm pelvic landmarks, 175 cm)
# yields ~97 / ~82 / ~100 cm chest / waist / hip circumferences
WIDTH_FACTOR = {"chest": 0.85, "waist": 0.865, "hip": 1.04}


@dataclass
class Measurements:
    height_cm: float
    shoulder_width_cm: float
    arm_length_cm: float
    torso_length_cm: float
    inseam_cm: float
    chest_circumference_cm: float
    waist_circumference_cm: float
    hip_circumference_cm: float

    def as_dict(self) -> dict[str, float]:
        return {k: round(v, 1) for k, v in self.__dict__.items()}


def ellipse_perimeter(a: float, b: float) -> float:
    """Ramanujan's second approximation."""
    if a <= 0 or b <= 0:
        return 0.0
    h = ((a - b) / (a + b)) ** 2
    return math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))


def _circumference(width_cm: float, depth_cm: float) -> float:
    return ellipse_perimeter(width_cm / 2, depth_cm / 2)


def measure(front: Body, height_cm: float, scale_cm: float,
            side_depths_cm: dict[str, float] | None = None) -> Measurements:
    ls, rs = front[BodyPoint.LEFT_SHOULDER], front[BodyPoint.RIGHT_SHOULDER]
    lh, rh = front[BodyPoint.LEFT_HIP], front[BodyPoint.RIGHT_HIP]

    shoulder_w = dist(ls, rs) * scale_cm
    hip_w = dist(lh, rh) * scale_cm

    arm = (dist(ls, front[BodyPoint.LEFT_ELBOW]) +
           dist(front[BodyPoint.LEFT_ELBOW], front[BodyPoint.LEFT_WRIST])) * scale_cm
    torso = dist(midpoint(ls, rs), midpoint(lh, rh)) * scale_cm
    inseam = (dist(lh, front[BodyPoint.LEFT_KNEE]) +
              dist(front[BodyPoint.LEFT_KNEE], front[BodyPoint.LEFT_ANKLE])) * scale_cm

    chest_w = shoulder_w * WIDTH_FACTOR["chest"]
    waist_w = hip_w * WIDTH_FACTOR["waist"]
    hip_w_soft = hip_w * WIDTH_FACTOR["hip"]

    depths = side_depths_cm or {}
    chest_d = depths.get("chest", chest_w * FALLBACK_DEPTH_RATIO["chest"])
    waist_d = depths.get("waist", waist_w * FALLBACK_DEPTH_RATIO["waist"])
    hip_d = depths.get("hip", hip_w_soft * FALLBACK_DEPTH_RATIO["hip"])

    return Measurements(
        height_cm=height_cm,
        shoulder_width_cm=shoulder_w,
        arm_length_cm=arm,
        torso_length_cm=torso,
        inseam_cm=inseam,
        chest_circumference_cm=_circumference(chest_w, chest_d),
        waist_circumference_cm=_circumference(waist_w, waist_d),
        hip_circumference_cm=_circumference(hip_w_soft, hip_d),
    )
