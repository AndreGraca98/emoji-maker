import io
from pathlib import Path

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import (
    HTMLResponse,
    JSONResponse,
    StreamingResponse,
)
from PIL import Image
from rembg import remove

app = FastAPI(title="Emoji Maker API")

BASE = Path.cwd()
UPLOAD_DIR = BASE / "data"
UPLOAD_DIR.mkdir(exist_ok=True)


@app.get("/", response_class=HTMLResponse)
def index():
    html = (BASE / "src" / "frontend" / "index.html").read_text(encoding="utf-8")
    return HTMLResponse(content=html)



@app.post("/api/remove-bg")
async def remove_bg(file: UploadFile = File(...)):
    """Remove background using U2-Net (via rembg) and return a PNG with alpha."""
    data = await file.read()
    try:
        img = Image.open(io.BytesIO(data)).convert("RGBA")
    except Exception:
        return JSONResponse({"error": "invalid image"}, status_code=400)

    # run rembg remove (U2-Net backend)
    out = remove(img)
    buf = io.BytesIO()
    out.save(buf, format="PNG")
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")
