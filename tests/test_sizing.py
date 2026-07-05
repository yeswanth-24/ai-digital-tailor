from digital_tailor.measurements import Measurements
from digital_tailor.sizing import recommend


def _m(chest=98.0, waist=82.0, hip=100.0, shoulder=44.0, arm=58.0, inseam=78.0):
    return Measurements(height_cm=175, shoulder_width_cm=shoulder, arm_length_cm=arm,
                        torso_length_cm=50, inseam_cm=inseam,
                        chest_circumference_cm=chest, waist_circumference_cm=waist,
                        hip_circumference_cm=hip)


def test_medium_top():
    recs = {r.garment: r for r in recommend(_m(chest=98.0))}
    assert recs["top"].size == "M"


def test_out_of_range_clamps():
    recs = {r.garment: r for r in recommend(_m(chest=140.0))}
    assert recs["top"].size == "XXL" and recs["top"].confidence == 0.5


def test_long_arms_note():
    recs = {r.garment: r for r in recommend(_m(arm=65.0))}
    assert any("sleeve" in n.lower() for n in recs["top"].fit_notes)


def test_hip_waist_mismatch_note():
    recs = {r.garment: r for r in recommend(_m(waist=74.0, hip=112.0))}
    assert any("hips" in n.lower() for n in recs["bottom"].fit_notes)


def test_pipeline_end_to_end():
    from digital_tailor.pipeline import analyze_bodies
    from tests.synthetic import make_body

    out = analyze_bodies(make_body(height_cm=175.0), 175.0)
    assert set(out) == {"measurements", "recommendations", "fit_prediction", "used_side_photo"}
    assert out["measurements"]["height_cm"] == 175.0
    assert len(out["recommendations"]) == 2
