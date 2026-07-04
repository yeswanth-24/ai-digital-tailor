"""FastAPI service: POST photos + height, get measurements and sizes."""
from __future__ import annotations

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from ..calibration import CalibrationError

app = FastAPI(title="AI Digital Tailor", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/measure")
async def measure_endpoint(
    height_cm: float = Form(...),
    front: UploadFile = File(...),
    side: UploadFile | None = File(None),
) -> dict:
    from ..pipeline import analyze_images
    from ..vision import NoPersonDetected

    try:
        return analyze_images(await front.read(), height_cm,
                              await side.read() if side else None)
    except (CalibrationError, NoPersonDetected, ValueError) as exc:
        raise HTTPException(422, str(exc))
