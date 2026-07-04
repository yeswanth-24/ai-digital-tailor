"""MediaPipe-backed landmark extraction (lazy import; front and side photos)."""
from __future__ import annotations

import numpy as np

from .landmarks import Body, BodyPoint, P


class NoPersonDetected(ValueError):
    pass


def extract_body(image_bgr: np.ndarray) -> Body:
    import cv2
    import mediapipe as mp

    with mp.solutions.pose.Pose(static_image_mode=True, model_complexity=2) as pose:
        res = pose.process(cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB))
    if not res.pose_landmarks:
        raise NoPersonDetected("No person detected in the photo.")
    return {bp: P(lm.x, lm.y, lm.visibility)
            for bp in BodyPoint
            for lm in [res.pose_landmarks.landmark[bp.value]]}


def side_depths(side_body: Body, scale_cm: float) -> dict[str, float]:
    """Approximate chest/waist/hip depth from a side-profile silhouette.

    With pose landmarks only, we use shoulder->hip sagittal offsets as a
    proxy. A segmentation-mask based width scan is a natural upgrade path.
    """
    sh = side_body[BodyPoint.LEFT_SHOULDER]
    hip = side_body[BodyPoint.LEFT_HIP]
    torso_depth = abs(sh.x - hip.x) * scale_cm
    base = max(torso_depth, 12.0)
    return {"chest": base * 1.6, "waist": base * 1.45, "hip": base * 1.55}
