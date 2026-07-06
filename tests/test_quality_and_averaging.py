import numpy as np

from digital_tailor.landmarks import BodyPoint, P
from digital_tailor.multi_view import average_bodies
from digital_tailor.quality import assess
from digital_tailor.skin import gray_world_gains, sample_skin_tone
from tests.synthetic import make_body


def test_good_pose_passes():
    r = assess(make_body())
    assert r.ok and r.issues == [] and r.score == 1.0


def test_low_visibility_flagged():
    body = dict(make_body())
    p = body[BodyPoint.LEFT_ANKLE]
    body[BodyPoint.LEFT_ANKLE] = P(p.x, p.y, 0.1)
    r = assess(body)
    assert not r.ok and any("visible" in i for i in r.issues)


def test_small_subject_flagged():
    r = assess(make_body(px_height=0.4))
    assert not r.ok and any("closer" in i for i in r.issues)


def test_tilted_shoulders_flagged():
    body = dict(make_body())
    ls = body[BodyPoint.LEFT_SHOULDER]
    body[BodyPoint.LEFT_SHOULDER] = P(ls.x, ls.y + 0.06, ls.visibility)
    r = assess(body)
    assert any("tilt" in i.lower() for i in r.issues)


def test_averaging_reduces_jitter():
    rng = np.random.default_rng(0)
    base = make_body()
    noisy = []
    for _ in range(5):
        b = {k: P(v.x + rng.normal(0, 0.004), v.y + rng.normal(0, 0.004), v.visibility)
             for k, v in base.items()}
        noisy.append(b)
    avg = average_bodies(noisy)

    def mean_err(b):
        return np.mean([abs(b[k].x - base[k].x) + abs(b[k].y - base[k].y) for k in base])

    # averaged landmarks are closer to ground truth than every single frame's mean error
    assert mean_err(avg) < min(mean_err(b) for b in noisy)


def test_gray_world_neutralises_tint():
    # scene with a strong blue cast
    img = np.full((100, 100, 3), (200, 120, 90), dtype=np.uint8)  # BGR
    gains = gray_world_gains(img)
    corrected = img[0, 0] * gains
    assert corrected.std() < 1.0  # channels equalised


def test_skin_tone_white_balance_applied():
    body = make_body()
    img = np.zeros((600, 400, 3), dtype=np.uint8)
    img[:, :] = (200, 120, 90)  # blue-cast scene
    toned = sample_skin_tone(img, body, white_balance=True)
    raw = sample_skin_tone(img, body, white_balance=False)
    assert max(toned) - min(toned) < max(raw) - min(raw)
