# AI Digital Tailor

Body measurements and clothing-size recommendations from two phone photos.
MediaPipe Pose extracts body landmarks from a front (and optionally side)
photo; the subject's stated height calibrates pixels to centimetres; torso
circumferences are estimated with an elliptical cross-section model; and a
size-chart engine returns sizes with fit notes ("long arms — check sleeve
length").

## Pipeline

```
front photo ──► MediaPipe Pose ──► landmarks ──► calibration (height_cm)
side photo  ──► (optional) sagittal depth estimate        │
                                                          ▼
                             linear measures (shoulder, arm, torso, inseam)
                                                          │
                             ellipse model ──► chest / waist / hip circumference
                                                          │
                                        size charts ──► size + fit notes
```

## Quick start

```bash
# requires Python 3.9–3.12 (MediaPipe has no 3.13 wheels yet)
pip install -r requirements.txt
uvicorn digital_tailor.api.main:app --reload

curl -F height_cm=178 -F front=@front.jpg -F side=@side.jpg localhost:8000/measure
```

Response:

```json
{
  "measurements": {"shoulder_width_cm": 44.9, "chest_circumference_cm": 101.3, "...": "..."},
  "recommendations": [
    {"garment": "top", "size": "M", "confidence": 0.81, "fit_notes": []},
    {"garment": "bottom", "size": "M", "confidence": 0.74,
     "fit_notes": ["Inseam ≈ 85 cm — look for 34\" leg options."]}
  ],
  "used_side_photo": true
}
```

## Design notes

- **Calibration** uses standard anthropometry (nose ≈ 93.5% of stature) so a
  single stated height converts normalized landmarks to centimetres.
- **Circumference from 2 views**: front width + side depth define an ellipse;
  Ramanujan's approximation gives the perimeter. With only a front photo,
  population depth/width ratios are used (clearly lower fidelity).
- **Deterministic, testable core** — the measurement and sizing layers are
  pure Python; tests build synthetic bodies with known ground-truth sizes and
  assert recovered measurements to within tolerance.
- **Honest limitations**: landmark-based widths under-represent soft tissue
  (compensated by calibrated factors); a segmentation-mask silhouette scan is
  the documented upgrade path for higher accuracy.

## Tests

```bash
pip install -r requirements-dev.txt && pytest -q
```

## License

MIT
