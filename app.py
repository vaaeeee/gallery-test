from flask import Flask, request, jsonify, send_from_directory, render_template
from werkzeug.utils import secure_filename
from pathlib import Path

ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

app = Flask(__name__, static_folder=None, template_folder="templates")
BASE = Path(__file__).parent.resolve()
UPLOAD_DIR = BASE / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB

def is_allowed(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_EXT

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/images")
def list_images():
    files = sorted(
        [f.name for f in UPLOAD_DIR.iterdir() if f.is_file() and is_allowed(f.name)]
    )
    # serve via /uploads/<filename>
    urls = [f"/uploads/{name}" for name in files]
    return jsonify({"images": urls})

@app.post("/api/upload")
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400
    if not is_allowed(file.filename):
        return jsonify({"error": "Unsupported file type"}), 415
    fname = secure_filename(file.filename)
    dest = UPLOAD_DIR / fname

    # avoid accidental overwrite by uniquifying
    if dest.exists():
        stem = dest.stem
        suffix = dest.suffix
        i = 1
        while dest.exists():
            dest = UPLOAD_DIR / f"{stem}_{i}{suffix}"
            i += 1

    file.save(dest)
    return jsonify({"ok": True, "url": f"/uploads/{dest.name}"}), 201

@app.get("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)

if __name__ == "__main__":
    app.run(debug=True)