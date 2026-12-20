# Local YouTube Downloader

A small local-only React + FastAPI application. The frontend runs in your browser;
the backend, yt-dlp and FFmpeg run on your Windows computer.

## Requirements

- Python 3.10+
- Node.js 20+
- FFmpeg installed and available in PATH
- yt-dlp (installed through `requirements.txt`)

## 1. Install backend

Open a terminal in the project folder:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

Check FFmpeg:

```powershell
ffmpeg -version
```

If the command is not found, install FFmpeg and add its `bin` folder to PATH.

## 2. Start backend

From the `backend` folder, with the virtual environment active:

```powershell
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

API docs: http://127.0.0.1:8000/docs

## 3. Install and start frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite, normally:

http://127.0.0.1:5173

## How it works

1. Paste a YouTube video URL and click "Kiểm tra".
2. Select a quality and click "Tải xuống".
3. The backend uses yt-dlp and FFmpeg on your computer.
4. The browser receives the resulting file.

## Notes

- Keep both terminals running while using the app.
- This project is configured for local use only. Do not expose port 8000 to the public Internet.
- The current implementation returns a file after yt-dlp finishes; it does not yet show live download progress.
- `--merge-output-format mp4` requests an MP4 container when streams are merged. It does not guarantee H.264 video in every case.
- Use the app only for content you are authorized to download and in compliance with the platform's terms.

## Video-Dowloader

pip install -U yt-dlp 

hoặc 

winget install yt-dlp.yt-dlp

yt-dlp -f "bv*[vcodec^=avc1]+ba[acodec^=mp4a]/b[ext=mp4]" --merge-output-format mp4 "YOUTUBE_URL"

