import os
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.after_request
def add_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response

@app.get("/")
def home():
    return jsonify({"ok": True, "message": "ShahalWeb backend is running"})

@app.post("/api/download")
def download():
    data = request.get_json(silent=True) or {}
    url = data.get("url")
    if not url:
        return jsonify({"error": "URL is required"}), 400

    file_type = data.get("type")
    return jsonify({
        "ok": True,
        "receivedUrl": url,
        "quality": data.get("quality"),
        "suggestedFilename": "shahalweb.mp3" if file_type == "audio" else "shahalweb.mp4"
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
