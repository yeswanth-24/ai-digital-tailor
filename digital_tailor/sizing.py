"""Size-chart matching and fit recommendations."""
from __future__ import annotations

from dataclasses import dataclass

from .measurements import Measurements

# unisex reference charts (cm); brands can override via SizeChart(...)
TOPS = {
    "XS": (81, 86), "S": (86, 94), "M": (94, 102),
    "L": (102, 110), "XL": (110, 118), "XXL": (118, 130),
}
BOTTOMS = {
    "XS": (66, 71), "S": (71, 79), "M": (79, 87),
    "L": (87, 95), "XL": (95, 103), "XXL": (103, 115),
}


@dataclass
class SizeRec:
    garment: str
    size: str
    confidence: float          # 0..1, distance from band edges
    fit_notes: list[str]


def _match(value_cm: float, chart: dict[str, tuple[float, float]]) -> tuple[str, float]:
    sizes = list(chart.items())
    for name, (lo, hi) in sizes:
        if lo <= value_cm < hi:
            centre = (lo + hi) / 2
            half = (hi - lo) / 2
            return name, round(1.0 - abs(value_cm - centre) / half, 2)
    if value_cm < sizes[0][1][0]:
        return sizes[0][0], 0.5
    return sizes[-1][0], 0.5


def recommend(m: Measurements) -> list[SizeRec]:
    recs = []

    top_size, top_conf = _match(m.chest_circumference_cm, TOPS)
    top_notes = []
    if m.shoulder_width_cm > 47 and top_size in ("XS", "S", "M"):
        top_notes.append("Broad shoulders for this chest size — consider sizing up or athletic fit.")
    if m.arm_length_cm > 62:
        top_notes.append("Long arms — check sleeve length; 'tall' variants will fit better.")
    recs.append(SizeRec("top", top_size, top_conf, top_notes))

    bottom_size, bottom_conf = _match(m.waist_circumference_cm, BOTTOMS)
    bottom_notes = []
    hip_size, _ = _match(m.hip_circumference_cm - 10, BOTTOMS)  # hip chart offset
    order = list(BOTTOMS)
    if order.index(hip_size) > order.index(bottom_size):
        bottom_notes.append("Hips are proportionally larger than waist — prefer stretch fabric or size up.")
    if m.inseam_cm > 84:
        bottom_notes.append(f"Inseam ≈ {m.inseam_cm:.0f} cm — look for 34\" leg options.")
    recs.append(SizeRec("bottom", bottom_size, bottom_conf, bottom_notes))
    return recs
