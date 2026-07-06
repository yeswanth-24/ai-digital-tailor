import numpy as np

from digital_tailor.landmarks import BodyPoint, P
from digital_tailor.multi_view import _averaged_front, analyze_views
from digital_tailor.reconstruction import Mesh, reconstruct
from digital_tailor.skin import sample_skin_tone
from tests.synthetic import make_body


def test_front_only_passthrough():
    front = make_body()
    assert _averaged_front(front, None) is front


def test_back_view_averages_widths():
    front = make_body(shoulder_cm=40.0)
    back = make_body(shoulder_cm=44.0)
    merged = _averaged_front(front, back)
    w = abs(merged[BodyPoint.RIGHT_SHOULDER].x - merged[BodyPoint.LEFT_SHOULDER].x)
    wf = abs(front[BodyPoint.RIGHT_SHOULDER].x - front[BodyPoint.LEFT_SHOULDER].x)
    wb = abs(back[BodyPoint.RIGHT_SHOULDER].x - back[BodyPoint.LEFT_SHOULDER].x)
    assert abs(w - (wf + wb) / 2) < 1e-9


def test_analyze_views_requires_front():
    try:
        analyze_views({"side": make_body()}, 175.0)
        assert False
    except ValueError as e:
        assert "front" in str(e).lower()


def test_analyze_views_reports_views_used():
    out = analyze_views({"front": make_body(), "back": make_body()}, 175.0)
    assert out["views_used"] == ["back", "front"]
    assert "fit_prediction" in out


def test_skin_tone_sampled_from_face_region():
    body = make_body()
    img = np.zeros((600, 400, 3), dtype=np.uint8)
    img[:, :] = (255, 0, 0)              # blue background (BGR)
    # paint the face/neck band skin-coloured
    img[int(0.05 * 600):int(0.30 * 600), :] = (120, 160, 210)  # BGR skin
    r, g, b = sample_skin_tone(img, body)
    assert abs(r - 210 / 255) < 0.02
    assert abs(g - 160 / 255) < 0.02
    assert abs(b - 120 / 255) < 0.02


def test_obj_vertex_colors_and_mtl():
    from digital_tailor.measurements import Measurements
    m = Measurements(175, 42, 58, 52, 80, 97, 82, 100)
    mesh = reconstruct(m)
    obj = mesh.to_obj(skin_rgb=(0.8, 0.6, 0.5))
    vline = next(l for l in obj.splitlines() if l.startswith("v "))
    assert len(vline.split()) == 7          # x y z r g b
    assert "usemtl skin" in obj
    mtl = Mesh.skin_mtl((0.8, 0.6, 0.5))
    assert "Kd 0.8000 0.6000 0.5000" in mtl
