# AI Digital Tailor

Upload a photo → extract body measurements → reconstruct a 3D body avatar →
predict clothing fit → preview the garment on your photo.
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

## Real-time web app

```bash
docker compose up          # then open http://localhost:8000
# or without docker:
uvicorn digital_tailor.api.main:app --reload
```

The browser app guides you through a three-pose capture (front / side /
back) with **live pose-quality feedback** — it polls `/quality` on preview
frames and tells you to step back, centre yourself, or level your shoulders
*before* capturing. Each pose is captured as a 3-frame burst and the
landmarks are **averaged to suppress jitter**. Results show measurements,
size probabilities, a try-on preview, and a skin-tone-matched 3D avatar
download. Camera access requires localhost or HTTPS.

## Mobile app (Flutter)

A native client lives in [`mobile/`](mobile/README.md): guided camera capture
with quality-gated retakes, results with size probabilities, try-on, and
avatar sharing. Run the backend with `--host 0.0.0.0` and point the app at
your machine's LAN IP.

## Quick start (API only)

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

## Modules

1. **Measurement extraction** — MediaPipe Pose landmarks + height calibration
   + elliptical cross-section circumference model (`/measure`).
2. **2D → 3D body reconstruction (multi-angle)** — upload front, side and
   back photos; the side view supplies true torso depth, the back view
   averages out camera yaw. A parametric mesh is lofted through the measured
   hip/waist/chest/shoulder ellipses with head and tapered limbs, and your
   **skin tone is sampled from the face/neck pixels** (robust median) and
   baked in as vertex colours + an MTL material. `/reconstruct` returns
   avatar.zip (OBJ + MTL) — open in Blender or MeshLab. A
   measurement-faithful avatar by design — no licensed SMPL weights
   required.
3. **Fit prediction model** — a multinomial logistic-regression classifier
   (pure numpy) trained on a synthetic anthropometric population; returns a
   size with calibrated probabilities and flags "between sizes" cases
   (`fit_prediction` in the `/measure` response).
4. **Virtual try-on preview** — a t-shirt polygon anchored to your shoulder,
   elbow and hip landmarks, widened by garment ease and alpha-blended onto
   the photo (`/tryon`, returns PNG).

## Tests

```bash
pip install -r requirements-dev.txt && pytest -q
```

## License

MIT
