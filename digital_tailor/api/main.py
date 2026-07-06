"""FastAPI service: POST photos + height, get measurements and sizes."""
from __future__ import annotations

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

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


@app.post("/reconstruct")
async def reconstruct_endpoint(
    height_cm: float = Form(...),
    front: UploadFile = File(...),
    side: UploadFile | None = File(None),
    back: UploadFile | None = File(None),
) -> Response:
    """Multi-angle 3D avatar: upload front (required), side and back photos
    (optional, improve depth/width accuracy). Returns a zip containing
    avatar.obj (with your sampled skin tone as vertex colours) + avatar.mtl.
    """
    import io
    import zipfile

    import cv2
    import numpy as np

    from ..calibration import cm_per_unit
    from ..measurements import measure
    from ..multi_view import _averaged_front, analyze_views  # noqa: F401
    from ..reconstruction import Mesh, reconstruct
    from ..skin import sample_skin_tone
    from ..vision import NoPersonDetected, extract_body, side_depths

    def decode(b: bytes):
        img = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Could not decode image.")
        return img

    try:
        front_img = decode(await front.read())
        front_body = extract_body(front_img)
        side_body = extract_body(decode(await side.read())) if side else None
        back_body = extract_body(decode(await back.read())) if back else None

        merged = _averaged_front(front_body, back_body)
        scale = cm_per_unit(merged, height_cm)
        depths = (side_depths(side_body, cm_per_unit(side_body, height_cm))
                  if side_body else None)
        m = measure(merged, height_cm, scale, depths)
        skin = sample_skin_tone(front_img, front_body)

        mesh = reconstruct(m)
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("avatar.obj", mesh.to_obj(skin_rgb=skin))
            z.writestr("avatar.mtl", Mesh.skin_mtl(skin))
        return Response(content=buf.getvalue(), media_type="application/zip",
                        headers={"Content-Disposition": "attachment; filename=avatar.zip"})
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
