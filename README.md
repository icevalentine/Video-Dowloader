# Video-Dowloader

pip install -U yt-dlp 

hoặc 

winget install yt-dlp.yt-dlp

yt-dlp -f "bv*[vcodec^=avc1]+ba[acodec^=mp4a]/b[ext=mp4]" --merge-output-format mp4 "YOUTUBE_URL"
