import math

from digital_tailor.calibration import cm_per_unit
from digital_tailor.measurements import ellipse_perimeter, measure
from tests.synthetic import make_body


def test_ellipse_circle_case():
    # circle of radius 10 -> perimeter 2*pi*10
    assert math.isclose(ellipse_perimeter(10, 10), 2 * math.pi * 10, rel_tol=1e-4)


def test_ellipse_degenerate():
    assert ellipse_perimeter(0, 10) == 0.0


def test_shoulder_width_recovered():
    body = make_body(height_cm=180.0, shoulder_cm=45.0)
    m = measure(body, 180.0, cm_per_unit(body, 180.0))
    assert math.isclose(m.shoulder_width_cm, 45.0, abs_tol=0.5)


def test_measurements_scale_with_height():
    small = make_body(height_cm=160.0)
    tall = make_body(height_cm=190.0)
    m_small = measure(small, 160.0, cm_per_unit(small, 160.0))
    m_tall = measure(tall, 190.0, cm_per_unit(tall, 190.0))
    assert m_tall.inseam_cm > m_small.inseam_cm
    assert m_tall.arm_length_cm > m_small.arm_length_cm


def test_circumferences_plausible():
    body = make_body(height_cm=175.0, shoulder_cm=42.0, hip_cm=34.0)
    m = measure(body, 175.0, cm_per_unit(body, 175.0))
    assert 70 < m.chest_circumference_cm < 130
    assert 60 < m.waist_circumference_cm < 120
    assert 80 < m.hip_circumference_cm < 140
