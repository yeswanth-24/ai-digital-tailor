"""FastAPI service: POST photos + height, get measurements and sizes."""
from __future__ import annotations

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import PlainTextResponse, Response

from ..calibration import CalibrationError

app = FastAPI(title="AI Digital Tailor", version="0.2.0")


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


@app.post("/reconstruct", response_class=PlainTextResponse)
async def reconstruct_endpoint(
    height_cm: float = Form(...),
    front: UploadFile = File(...),
) -> str:
    """Returns a 3D body mesh (Wavefront OBJ) reconstructed from the photo."""
    import cv2
    import numpy as np

    from ..calibration import cm_per_unit
    from ..measurements import measure
    from ..reconstruction import reconstruct
    from ..vision import NoPersonDetected, extract_body

    try:
        img = cv2.imdecode(np.frombuffer(await front.read(), np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Could not decode image.")
        body = extract_body(img)
        m = measure(body, height_cm, cm_per_unit(body, height_cm))
        return reconstruct(m).to_obj()
    except (CalibrationError, NoPersonDetected, ValueError) as exc:
        raise HTTPException(422, str(exc))


@app.post("/tryon")
async def tryon_endpoint(
    front: UploadFile = File(...),
    color: str = Form("navy"),
) -> Response:
    """Returns the photo with a t-shirt preview blended on (PNG)."""
    import cv2
    import numpy as np

    from ..tryon import render_tryon
    from ..vision import NoPersonDetected, extract_body

    palette = {"navy": (96, 48, 16), "black": (24, 24, 24), "white": (235, 235, 235),
               "red": (40, 40, 180), "green": (60, 130, 40)}
    if color not in palette:
        raise HTTPException(422, f"Unknown color {color!r}. Options: {sorted(palette)}")
    try:
        img = cv2.imdecode(np.frombuffer(await front.read(), np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Could not decode image.")
        out = render_tryon(img, extract_body(img), palette[color])
        ok, buf = cv2.imencode(".png", out)
        return Response(content=buf.tobytes(), media_type="image/png")
    except (NoPersonDetected, ValueError) as exc:
        raise HTTPException(422, str(exc))
