from digital_tailor.tryon import shirt_polygon
from tests.synthetic import make_body


def test_polygon_shape_and_order():
    poly = shirt_polygon(make_body())
    assert len(poly) == 8
    xs, ys = zip(*poly)
    assert all(0 <= v <= 1.2 for v in xs) and all(0 <= v <= 1.2 for v in ys)


def test_garment_wider_than_body():
    body = make_body(shoulder_cm=42.0)
    poly = shirt_polygon(body, ease=1.3)
    from digital_tailor.landmarks import BodyPoint
    body_w = abs(body[BodyPoint.RIGHT_SHOULDER].x - body[BodyPoint.LEFT_SHOULDER].x)
    garment_w = poly[7][0] - poly[0][0]
    assert garment_w > body_w


def test_hem_below_hips():
    body = make_body()
    from digital_tailor.landmarks import BodyPoint
    hem_y = shirt_polygon(body)[3][1]
    assert hem_y > body[BodyPoint.LEFT_HIP].y
