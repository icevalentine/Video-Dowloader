import { useState } from "react";

const API_BASE = "http://127.0.0.1:8000";

export default function App() {
  const [url, setUrl] = useState("");
  const [quality, setQuality] = useState("best");
  const [video, setVideo] = useState(null);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function inspectVideo(event) {
    event.preventDefault();
    setError("");
    setStatus("");
    setVideo(null);

    if (!url.trim()) {
      setError("Vui lòng nhập URL YouTube.");
      return;
    }

    setBusy(true);
    setStatus("Đang lấy thông tin video...");
    try {
      const response = await fetch(`${API_BASE}/api/info`, {
        method: "POST",
		mode: "cors",
		targetAddressSpace: "loopback",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: url.trim() })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Không lấy được thông tin video.");
      setVideo(data);
      setStatus("Đã tìm thấy video. Bạn có thể tải xuống.");
    } catch (err) {
      setError(err.message || "Không thể kết nối backend. Hãy kiểm tra server.");
      setStatus("");
    } finally {
      setBusy(false);
    }
  }

  async function downloadVideo() {
    setError("");
    setBusy(true);
    setStatus("Đang tải video. Hãy chờ, thời gian phụ thuộc vào dung lượng video...");
    try {
      const response = await fetch(`${API_BASE}/api/download`, {
        method: "POST",
		mode: "cors",
		targetAddressSpace: "loopback",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: url.trim(), quality })
      });

      if (!response.ok) {
        let message = "Tải video thất bại.";
        try {
          const data = await response.json();
          message = data.detail || message;
        } catch {}
        throw new Error(message);
      }

      const blob = await response.blob();
      const disposition = response.headers.get("Content-Disposition") || "";
      const match = disposition.match(/filename\*=UTF-8''([^;]+)|filename="?([^"]+)"?/i);
      const filename = match
        ? decodeURIComponent(match[1] || match[2])
        : "youtube-video.mp4";

      const objectUrl = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = objectUrl;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(objectUrl);
      setStatus("Đã tải video xuống.");
    } catch (err) {
      setError(err.message || "Không thể tải video.");
      setStatus("");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="page">
      <section className="downloader">
        <div className="brand-mark" aria-hidden="true">▶</div>
        <p className="eyebrow">LOCAL VIDEO TOOL</p>
        <h1>Video Downloader</h1>
        <p className="subtitle">Dán liên kết YouTube để lấy thông tin và tải video về máy.</p>

        <form onSubmit={inspectVideo}>
          <label htmlFor="video-url">Đường dẫn video</label>
          <div className="url-row">
            <input
              id="video-url"
              type="url"
              placeholder="https://www.youtube.com/watch?v=..."
              value={url}
              onChange={(event) => {
                setUrl(event.target.value);
                setVideo(null);
                setError("");
                setStatus("");
              }}
              required
            />
            <button type="submit" disabled={busy}>Kiểm tra</button>
          </div>
        </form>

        {video && (
          <div className="video-card">
            {video.thumbnail && <img src={video.thumbnail} alt="" />}
            <div className="video-details">
              <h2>{video.title}</h2>
              <p>
                {video.duration ? `${Math.floor(video.duration / 60)} phút ${video.duration % 60} giây` : "Không rõ thời lượng"}
                {video.uploader ? ` · ${video.uploader}` : ""}
              </p>
            </div>
          </div>
        )}

        <div className="download-row">
          <div className="quality-control">
            <label htmlFor="quality">Chất lượng</label>
            <select id="quality" value={quality} onChange={(e) => setQuality(e.target.value)}>
              <option value="best">Tốt nhất có thể</option>
              <option value="1080">Tối đa 1080p</option>
              <option value="720">Tối đa 720p</option>
              <option value="480">Tối đa 480p</option>
            </select>
          </div>
          <button className="download-button" onClick={downloadVideo} disabled={!video || busy}>
            {busy ? "Đang xử lý..." : "↓ Tải xuống"}
          </button>
        </div>

        {status && <p className="status" role="status">{status}</p>}
        {error && <p className="error" role="alert">{error}</p>}

        <p className="footnote">
          Backend chạy trên máy tính của bạn tại 127.0.0.1:8000. Chỉ tải nội dung
          mà bạn có quyền tải xuống.
        </p>
      </section>
    </main>
  );
}
