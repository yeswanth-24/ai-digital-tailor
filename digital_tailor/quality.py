"""Pose-quality assessment for guided capture.

Runs on every preview frame so the UI can tell the user how to fix their
pose *before* capture ("step back — feet not visible") instead of failing
after. Pure landmark geometry; no image dependency.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .landmarks import Body, BodyPoint

CORE_POINTS = [BodyPoint.NOSE, BodyPoint.LEFT_SHOULDER, BodyPoint.RIGHT_SHOULDER,
               BodyPoint.LEFT_HIP, BodyPoint.RIGHT_HIP,
               BodyPoint.LEFT_ANKLE, BodyPoint.RIGHT_ANKLE,
               BodyPoint.LEFT_HEEL, BodyPoint.RIGHT_HEEL]


@dataclass
class QualityReport:
    ok: bool
    issues: list[str] = field(default_factory=list)
    score: float = 1.0


def assess(body: Body, min_visibility: float = 0.5) -> QualityReport:
    issues: list[str] = []

    hidden = [p.name.replace("_", " ").lower() for p in CORE_POINTS
              if body[p].visibility < min_visibility]
    if hidden:
        issues.append(f"Not clearly visible: {', '.join(hidden)}.")

    nose = body[BodyPoint.NOSE]
    heel_y = max(body[BodyPoint.LEFT_HEEL].y, body[BodyPoint.RIGHT_HEEL].y)
    extent = heel_y - nose.y
    if nose.y < 0.03 or heel_y > 0.99:
        issues.append("Whole body must be inside the frame — step back.")
    elif extent < 0.55:
        issues.append("You look small in the frame — move closer to the camera.")

    ls, rs = body[BodyPoint.LEFT_SHOULDER], body[BodyPoint.RIGHT_SHOULDER]
    if abs(rs.x - ls.x) > 0.02:  # facing camera (not side view)
        tilt = math.degrees(math.atan2(rs.y - ls.y, rs.x - ls.x))
        tilt = min(abs(tilt), abs(180 - abs(tilt)))
        if tilt > 8:
            issues.append("Shoulders are tilted — stand straight / level the camera.")

    cx = (ls.x + rs.x) / 2
    if not 0.30 <= cx <= 0.70:
        issues.append("Move to the centre of the frame.")

    score = max(0.0, 1.0 - 0.25 * len(issues))
    return QualityReport(ok=not issues, issues=issues, score=round(score, 2))
