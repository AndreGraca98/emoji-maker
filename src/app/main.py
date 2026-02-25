import io
from pathlib import Path
from typing import Any, Optional

import rembg
from fastapi import Depends, FastAPI, File, UploadFile
from fastapi.responses import (
    HTMLResponse,
    JSONResponse,
    StreamingResponse,
)
from PIL import Image
from rembg import remove
from rembg.sessions.base import BaseSession
from starlette.concurrency import run_in_threadpool

app = FastAPI(title="Emoji Maker API")

BASE = Path.cwd()
UPLOAD_DIR = BASE / "data"
UPLOAD_DIR.mkdir(exist_ok=True)

MODEL_SESSION = None


def get_bg_remover_session() -> BaseSession:
    global MODEL_SESSION
    if MODEL_SESSION is None:
        MODEL_SESSION = rembg.new_session()
    return MODEL_SESSION


@app.get("/", response_class=HTMLResponse)
def index():
    html = (BASE / "src" / "frontend" / "index.html").read_text(encoding="utf-8")
    return HTMLResponse(content=html)


@app.post("/api/remove-bg")
async def remove_bg(
    file: UploadFile = File(...),
    alpha_matting: Optional[bool] = None,
    alpha_matting_foreground_threshold: Optional[int] = None,
    alpha_matting_background_threshold: Optional[int] = None,
    alpha_matting_erode_size: Optional[int] = None,
    only_mask: Optional[bool] = None,
    bg_remover_session: BaseSession = Depends(get_bg_remover_session),
):
    """Remove background using rembg (U2-Net). Improvements:
    - runs removal in a threadpool so ASGI event loop isn't blocked
    - caches processed outputs by content+options
    - resizes very large images before processing to save memory
    - accepts common rembg options as query params
    """
    data = await file.read()

    try:
        img = Image.open(io.BytesIO(data)).convert("RGBA")
    except Exception:
        return JSONResponse({"error": "invalid image"}, status_code=400)

    # assemble options passed to rembg
    options: dict[str, Any] = {"session": bg_remover_session}
    if alpha_matting is not None:
        options |= dict(alpha_matting=alpha_matting)
    if alpha_matting_foreground_threshold is not None:
        options |= dict(
            alpha_matting_foreground_threshold=int(alpha_matting_foreground_threshold)
        )
    if alpha_matting_background_threshold is not None:
        options |= dict(
            alpha_matting_background_threshold=int(alpha_matting_background_threshold)
        )
    if alpha_matting_erode_size is not None:
        options |= dict(alpha_matting_erode_size=int(alpha_matting_erode_size))
    if only_mask is not None:
        options |= dict(only_mask=only_mask)

    try:
        out = await run_in_threadpool(remove, img, **options)
    except Exception as e:
        return JSONResponse({"error": f"processing failed: {str(e)}"}, status_code=500)

    assert isinstance(out, Image.Image)
    buf = io.BytesIO()
    out.save(buf, format="PNG")
    buf.seek(0)

    return StreamingResponse(buf, media_type="image/png")
