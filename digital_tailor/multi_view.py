"""Multi-angle capture: combine front / side / back photos.

- front (required): widths, limb lengths, calibration
- side (optional): true sagittal depths for chest/waist/hip ellipses
- back (optional): second width estimate, averaged with the front for
  robustness against slight camera yaw
"""
from __future__ import annotations

from dataclasses import asdict

from .calibration import cm_per_unit
from .landmarks import Body, BodyPoint, P
from .measurements import Measurements, measure
from .sizing import recommend


def average_bodies(bodies: list[Body]) -> Body:
    """Average landmark positions across frames captured in a burst.

    MediaPipe jitters a few pixels frame to frame; the mean of 3-5 frames is
    measurably steadier than any single frame."""
    if not bodies:
        raise ValueError("No frames to average.")
    if len(bodies) == 1:
        return bodies[0]
    out: Body = {}
    for point in bodies[0]:
        xs = [b[point].x for b in bodies]
        ys = [b[point].y for b in bodies]
        vis = [b[point].visibility for b in bodies]
        out[point] = P(sum(xs) / len(xs), sum(ys) / len(ys), sum(vis) / len(vis))
    return out


def _averaged_front(front: Body, back: Body | None) -> Body:
    """Average left-right symmetric widths between front and mirrored back."""
    if back is None:
        return front
    merged: dict = dict(front)
    for lp, rp in ((BodyPoint.LEFT_SHOULDER, BodyPoint.RIGHT_SHOULDER),
                   (BodyPoint.LEFT_HIP, BodyPoint.RIGHT_HIP)):
        fw = abs(front[rp].x - front[lp].x)
        bw = abs(back[rp].x - back[lp].x)
        scale = ((fw + bw) / 2) / fw if fw else 1.0
        cx = (front[lp].x + front[rp].x) / 2
        merged[lp] = P(cx - (cx - front[lp].x) * scale, front[lp].y, front[lp].visibility)
        merged[rp] = P(cx + (front[rp].x - cx) * scale, front[rp].y, front[rp].visibility)
    return merged


def analyze_views(views: dict[str, Body], height_cm: float) -> dict:
    """views: {"front": Body, "side": Body|None, "back": Body|None}"""
    if "front" not in views or views["front"] is None:
        raise ValueError("A front photo is required.")
    front = _averaged_front(views["front"], views.get("back"))
    scale = cm_per_unit(front, height_cm)
    depths = None
    if views.get("side") is not None:
        from .vision import side_depths
        depths = side_depths(views["side"], cm_per_unit(views["side"], height_cm))
    m: Measurements = measure(front, height_cm, scale, depths)
    from .fit_model import get_model
    return {
        "measurements": m.as_dict(),
        "recommendations": [asdict(r) for r in recommend(m)],
        "fit_prediction": get_model().predict(m),
        "views_used": sorted(k for k, v in views.items() if v is not None),
    }
