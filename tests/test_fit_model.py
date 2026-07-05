import numpy as np

from digital_tailor.fit_model import SIZES, get_model, synth_population, train
from digital_tailor.measurements import Measurements


def _m(chest, waist=None, hip=None, height=175.0):
    return Measurements(height_cm=height, shoulder_width_cm=44, arm_length_cm=58,
                        torso_length_cm=52, inseam_cm=80,
                        chest_circumference_cm=chest,
                        waist_circumference_cm=waist or chest - 14,
                        hip_circumference_cm=hip or chest + 2)


def test_holdout_accuracy():
    model = train(seed=7)
    X, y = synth_population(n_per_size=200, seed=99)  # unseen population
    pred = model.predict_proba(np.array(X)).argmax(axis=1)
    acc = (pred == y).mean()
    assert acc > 0.80, f"holdout accuracy {acc:.2f}"


def test_band_centres_predicted_confidently():
    model = get_model()
    out = model.predict(_m(chest=98.0))   # centre of M band
    assert out["size"] == "M"
    assert out["confidence"] > 0.5


def test_between_sizes_flagged():
    model = get_model()
    out = model.predict(_m(chest=94.0))   # S/M boundary
    assert out["size"] in ("S", "M")
    assert "note" in out or out["confidence"] < 0.9


def test_probabilities_sum_to_one():
    out = get_model().predict(_m(chest=105.0))
    assert abs(sum(out["probabilities"].values()) - 1.0) < 0.01
    assert set(out["probabilities"]) == set(SIZES)
