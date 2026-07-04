"""Body landmark schema shared across the pipeline.

Coordinates are normalized image space (x right, y down), as produced by
MediaPipe Pose. The measurement layer is pure Python so it can be tested
with synthetic bodies of known proportions.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class BodyPoint(IntEnum):
    NOSE = 0
    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_ELBOW = 13
    RIGHT_ELBOW = 14
    LEFT_WRIST = 15
    RIGHT_WRIST = 16
    LEFT_HIP = 23
    RIGHT_HIP = 24
    LEFT_KNEE = 25
    RIGHT_KNEE = 26
    LEFT_ANKLE = 27
    RIGHT_ANKLE = 28
    LEFT_HEEL = 29
    RIGHT_HEEL = 30


@dataclass(frozen=True)
class P:
    x: float
    y: float
    visibility: float = 1.0


Body = dict[BodyPoint, P]


def dist(a: P, b: P) -> float:
    return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5


def midpoint(a: P, b: P) -> P:
    return P((a.x + b.x) / 2, (a.y + b.y) / 2)
