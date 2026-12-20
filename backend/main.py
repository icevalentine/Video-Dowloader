import shutil
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from pydantic import BaseModel, Field

from downloader import extract_video_info, download_video


app = FastAPI(title="Local YouTube Downloader", version="1.0.0")

# The Vite dev server is local. Add your exact GitHub Pages origin here
# only if you later decide to use the deployed frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "https://icevalentine.github.io",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class VideoRequest(BaseModel):
    url: str = Field(min_length=10, max_length=2048)


class DownloadRequest(VideoRequest):
    quality: str = "best"


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/info")
def video_info(request: VideoRequest):
    try:
        return extract_video_info(request.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Không lấy được thông tin video: {exc}")


@app.post("/api/download")
def download(request: DownloadRequest):
    temp_dir = None
    try:
        file_path, filename, temp_dir = download_video(request.url, request.quality)

        return FileResponse(
            path=file_path,
            media_type="video/mp4",
            filename=filename,
            background=BackgroundTask(shutil.rmtree, temp_dir, ignore_errors=True),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Tải video thất bại: {exc}")
    finally:
        # FileResponse streams after this endpoint returns, so deleting here
        # would be too early. Cleanup is handled by the response background task below.
        pass
