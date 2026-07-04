import math

import pytest

from digital_tailor.calibration import CalibrationError, cm_per_unit
from tests.synthetic import make_body


def test_scale_recovers_truth():
    body = make_body(height_cm=175.0, px_height=0.85)
    scale = cm_per_unit(body, 175.0)
    assert math.isclose(scale, 175.0 * 0.935 / 0.85, rel_tol=1e-6)


def test_rejects_implausible_height():
    with pytest.raises(CalibrationError):
        cm_per_unit(make_body(), 20.0)


def test_rejects_tiny_subject():
    body = make_body(px_height=0.03)
    with pytest.raises(CalibrationError):
        cm_per_unit(body, 175.0)
