from digital_tailor.measurements import Measurements
from digital_tailor.reconstruction import _ellipse_radii, reconstruct


def _m():
    return Measurements(height_cm=175, shoulder_width_cm=42, arm_length_cm=58,
                        torso_length_cm=52, inseam_cm=80,
                        chest_circumference_cm=97, waist_circumference_cm=82,
                        hip_circumference_cm=100)


def test_ellipse_inversion_roundtrip():
    from digital_tailor.measurements import ellipse_perimeter
    a, b = _ellipse_radii(100.0, 0.75)
    assert abs(ellipse_perimeter(a, b) - 100.0) < 0.1
    assert abs(b / a - 0.75) < 1e-6


def test_mesh_is_well_formed():
    mesh = reconstruct(_m())
    assert len(mesh.vertices) > 200
    assert len(mesh.faces) > 400
    n = len(mesh.vertices)
    assert all(0 <= i < n for f in mesh.faces for i in f)


def test_mesh_dimensions_match_body():
    mesh = reconstruct(_m())
    ys = [v[1] for v in mesh.vertices]
    # mesh spans from foot level (hip - inseam) to top of head
    assert min(ys) < 15.0
    assert 160.0 < max(ys) < 180.0


def test_obj_export_parses():
    obj = reconstruct(_m()).to_obj()
    v = [l for l in obj.splitlines() if l.startswith("v ")]
    f = [l for l in obj.splitlines() if l.startswith("f ")]
    assert len(v) > 200 and len(f) > 400
    # every face index within bounds (OBJ is 1-indexed)
    for line in f:
        assert all(1 <= int(i) <= len(v) for i in line.split()[1:])
