import os
import tempfile
import shutil
from flask import Flask, request, jsonify, send_file, after_this_request
import yt_dlp

app = Flask(__name__)


@app.after_request
def add_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.get("/")
def home():
    return jsonify({"ok": True, "message": "ShahalWeb backend is running"})


@app.route("/api/download", methods=["POST", "OPTIONS"])
def download():
    if request.method == "OPTIONS":
        return "", 204

    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not url:
        return jsonify({"error": "URL is required"}), 400

    file_type = (data.get("type") or "video").lower()
    quality = (data.get("quality") or "720p").lower()

    temp_dir = tempfile.mkdtemp(prefix="shahalweb_")

    @after_this_request
    def cleanup(response):
        shutil.rmtree(temp_dir, ignore_errors=True)
        return response

    outtmpl = os.path.join(temp_dir, "media.%(ext)s")

    ydl_opts = {
        "outtmpl": outtmpl,
        "noplaylist": True,
        "quiet": True,
    }

    if file_type == "audio":
        ydl_opts["format"] = "bestaudio/best"
        download_name = "shahalweb.mp3"
    else:
        height_map = {
            "1080p": 1080,
            "720p": 720,
            "480p": 480,
        }
        max_h = height_map.get(quality)
        if max_h:
            ydl_opts["format"] = f"best[height<={max_h}]/best"
        else:
            ydl_opts["format"] = "best"
        download_name = "shahalweb.mp4"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            downloaded_path = ydl.prepare_filename(info)

            if not os.path.exists(downloaded_path):
                files = os.listdir(temp_dir)
                if not files:
                    return jsonify({"error": "Could not download media file"}), 500
                downloaded_path = os.path.join(temp_dir, files[0])

        return send_file(
            downloaded_path,
            as_attachment=True,
            download_name=download_name,
        )
    except Exception as exc:
        shutil.rmtree(temp_dir, ignore_errors=True)
        return jsonify({"error": f"Download failed: {str(exc)}"}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
