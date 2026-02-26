import hashlib
import io
import json
from pathlib import Path
from typing import Any, Optional

import rembg
from fastapi import Depends, FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from PIL import Image
from rembg import remove
from rembg.sessions.base import BaseSession
from starlette.concurrency import run_in_threadpool

app = FastAPI(title="Emoji Maker API")

ROOT = Path(__file__).parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


MODEL_SESSION: Optional[BaseSession] = None


def get_bg_remover_session() -> BaseSession:
    global MODEL_SESSION
    if MODEL_SESSION is None:
        MODEL_SESSION = rembg.new_session()
    return MODEL_SESSION


@app.get("/", response_class=HTMLResponse)
def index():
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    return HTMLResponse(content=html)


def _make_cache_key(data_bytes: bytes, opts: dict[str, Any]) -> str:
    h = hashlib.sha256()
    h.update(data_bytes)
    h.update(json.dumps(opts, sort_keys=True, default=str).encode())
    return h.hexdigest()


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
    """Remove background using rembg (U2-Net).

    Behavior:
    - Accepts uploaded image, verifies it's valid
    - Downscales very large images to save memory
    - Uses a shared rembg session
    - Runs removal in a threadpool
    - Caches processed PNGs under `data/processed/` using a deterministic key
    - Returns a `FileResponse` pointing to the cached PNG
    """
    data = await file.read()

    try:
        img = Image.open(io.BytesIO(data)).convert("RGBA")
    except Exception:
        return JSONResponse({"error": "invalid image"}, status_code=400)

    # Resize huge images to avoid excessive memory usage
    max_dim = 2048
    if max(img.width, img.height) > max_dim:
        ratio = max_dim / max(img.width, img.height)
        new_size = (int(img.width * ratio), int(img.height * ratio))
        img = img.resize(new_size, Image.Resampling.LANCZOS)

    # assemble options for rembg
    options: dict[str, Any] = {
        "session": bg_remover_session,
        # "force_return_bytes": True,
    }
    if alpha_matting is not None:
        options["alpha_matting"] = bool(alpha_matting)
    if alpha_matting_foreground_threshold is not None:
        options["alpha_matting_foreground_threshold"] = int(
            alpha_matting_foreground_threshold
        )
    if alpha_matting_background_threshold is not None:
        options["alpha_matting_background_threshold"] = int(
            alpha_matting_background_threshold
        )
    if alpha_matting_erode_size is not None:
        options["alpha_matting_erode_size"] = int(alpha_matting_erode_size)
    if only_mask is not None:
        options["only_mask"] = bool(only_mask)

    # caching key based on original bytes and options
    cache_key = _make_cache_key(data, options)
    cached_path = PROCESSED_DIR / f"{cache_key}.png"
    if cached_path.exists():
        return StreamingResponse(cached_path.open("rb"), media_type="image/png")

    try:
        out = await run_in_threadpool(remove, img, **options)
    except Exception as e:
        return JSONResponse({"error": f"processing failed: {e}"}, status_code=500)

    if not isinstance(out, (Image.Image)):
        return JSONResponse(
            {"error": "rembg returned unsupported type"}, status_code=500
        )

    try:
        buf = io.BytesIO()
        out.save(buf, format="PNG")
        buf.seek(0)
        with cached_path.open("wb") as fh:
            fh.write(buf.getbuffer())
    except Exception as e:
        return JSONResponse(
            {"error": f"failed to write cache file: {e}"}, status_code=500
        )

    # return the image as a stream from memory
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")
