from pathlib import Path
from urllib.parse import urlparse
import re
import tempfile

from yt_dlp import YoutubeDL


ALLOWED_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be",
    "www.youtube-nocookie.com",
}


def validate_youtube_url(url: str) -> str:
    url = url.strip()
    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"}:
        raise ValueError("URL phải bắt đầu bằng http:// hoặc https://")

    host = (parsed.hostname or "").lower()
    if host not in ALLOWED_HOSTS:
        raise ValueError("Hiện tại chỉ hỗ trợ URL video YouTube.")

    if host == "youtu.be" and not parsed.path.strip("/"):
        raise ValueError("URL YouTube không hợp lệ.")

    if host != "youtu.be" and not (
        parsed.path == "/watch" and parsed.query
        or parsed.path.startswith(("/shorts/", "/embed/"))
    ):
        raise ValueError("Hãy nhập URL của một video YouTube, không phải trang chủ hoặc playlist.")

    return url


def extract_video_info(url: str) -> dict:
    url = validate_youtube_url(url)
    options = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "skip_download": True,
    }

    with YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=False)

    if not info:
        raise RuntimeError("Không lấy được thông tin video.")

    return {
        "id": info.get("id"),
        "title": info.get("title") or "youtube-video",
        "duration": info.get("duration"),
        "thumbnail": info.get("thumbnail"),
        "uploader": info.get("uploader"),
    }


def safe_filename(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(" .")
    return (name[:150] or "youtube-video") + ".mp4"


def download_video(url: str, quality: str) -> tuple[Path, str, Path]:
    """
    Downloads one video to a temporary directory.
    Returns (file_path, download_filename, temp_directory).
    The caller must remove temp_directory after streaming the response.
    """
    url = validate_youtube_url(url)

    if quality not in {"best", "1080", "720", "480"}:
        raise ValueError("Chất lượng video không hợp lệ.")

    temp_dir = Path(tempfile.mkdtemp(prefix="youtube_downloader_"))

    if quality == "best":
        format_selector = "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b"
    else:
        height = int(quality)
        format_selector = (
            f"bv*[ext=mp4][height<={height}]+ba[ext=m4a]/"
            f"b[ext=mp4][height<={height}]/"
            f"bv*[height<={height}]+ba/b[height<={height}]"
        )

    options = {
        "format": format_selector,
        "outtmpl": str(temp_dir / "%(title).150B [%(id)s].%(ext)s"),
        "merge_output_format": "mp4",
        "postprocessors": [
            {"key": "FFmpegVideoConvertor", "preferedformat": "mp4"}
        ],
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "windowsfilenames": True,
        "overwrites": True,
    }

    try:
        with YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
            prepared = Path(ydl.prepare_filename(info))

        # When yt-dlp merges separate streams, the final file normally uses .mp4.
        candidates = list(temp_dir.glob("*.mp4"))
        if not candidates:
            candidates = [p for p in temp_dir.iterdir() if p.is_file() and p != prepared]

        if not candidates and prepared.exists():
            candidates = [prepared]

        if not candidates:
            raise RuntimeError("yt-dlp không tạo được file video đầu ra.")

        output = max(candidates, key=lambda p: p.stat().st_size)
        download_name = safe_filename(info.get("title") or "youtube-video")
        return output, download_name, temp_dir

    except Exception:
        for item in temp_dir.glob("*"):
            if item.is_file():
                item.unlink(missing_ok=True)
        temp_dir.rmdir()
        raise
