"""
Flask сервер для real-time saliency аналізу через SUM.
Запуск у WSL:
  conda activate sum
  cd /mnt/d/yonaaani/Course-work
  python src/server.py
Доступний з Windows Chrome як http://localhost:5000
"""
import io
import os
import sys
import base64
import tempfile
from pathlib import Path

# SUM потребує cwd = SUM/ (шукає ваги відносно cwd)
SUM_DIR = Path(__file__).resolve().parent.parent / "SUM"
os.chdir(SUM_DIR)
sys.path.insert(0, str(SUM_DIR))

import cv2
import numpy as np
import torch
from flask import Flask, request, jsonify
from flask_cors import CORS

from net import SUM, load_and_preprocess_image, predict_saliency_map, write_heatmap_to_image
from net.configs.config_setting import setting_config
from inference import setup_model

app = Flask(__name__)
CORS(app)

CONDITION = 3  # UI mode

print("Loading SUM model...", flush=True)
DEVICE = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
MODEL = setup_model(DEVICE)
MODEL.eval()
print(f"SUM ready on {DEVICE}", flush=True)


def colorize(gray: np.ndarray) -> np.ndarray:
    """grayscale uint8 → RGBA colormap з прозорістю по saliency"""
    colored = cv2.applyColorMap(gray, cv2.COLORMAP_JET)
    r, g, b = cv2.split(cv2.cvtColor(colored, cv2.COLOR_BGR2RGB))
    alpha = np.clip(gray.astype(np.float32) / 255.0 * 1.9, 0, 0.85)
    alpha = (alpha * 255).astype(np.uint8)
    return cv2.merge([r, g, b, alpha])


@app.route("/health")
def health():
    return jsonify({"status": "ok", "device": str(DEVICE)})


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(force=True)
    if not data or "image" not in data:
        return jsonify({"error": "missing image"}), 400

    try:
        b64 = data["image"].split(",")[-1]
        img_bytes = base64.b64decode(b64)
        nparr = np.frombuffer(img_bytes, np.uint8)
        img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    except Exception as e:
        return jsonify({"error": f"decode: {e}"}), 400

    orig_h, orig_w = img_bgr.shape[:2]

    # зберігаємо у temp і використовуємо SUM pipeline
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        tmp_in = f.name
    with tempfile.TemporaryDirectory() as tmp_out_dir:
        cv2.imwrite(tmp_in, img_bgr)
        try:
            img_tensor, orig_size = load_and_preprocess_image(tmp_in)
            with torch.no_grad():
                sal = predict_saliency_map(img_tensor, CONDITION, MODEL, DEVICE)
            tmp_out = os.path.join(tmp_out_dir, "sal.png")
            write_heatmap_to_image(sal, orig_size, tmp_out)
            sal_gray = cv2.imread(tmp_out, cv2.IMREAD_GRAYSCALE)
        finally:
            os.unlink(tmp_in)

    if sal_gray is None:
        return jsonify({"error": "inference failed"}), 500

    rgba = colorize(sal_gray)
    success, buf = cv2.imencode(".png", cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
    if not success:
        return jsonify({"error": "encode failed"}), 500

    b64_out = base64.b64encode(buf.tobytes()).decode()
    return jsonify({"heatmap": f"data:image/png;base64,{b64_out}"})


if __name__ == "__main__":
    print("Starting server on http://0.0.0.0:5000 ...", flush=True)
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=False)
