"""Local-only breadboard camera and image inference server."""
import argparse
import base64
import io
import json
import os
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from circuit import check_circuit

ROOT = Path(__file__).resolve().parent
LOCK = threading.Lock()
MODEL = None
MODEL_PATH = ROOT / "models/best.pt"


def model():
    global MODEL
    if MODEL is None:
        if not MODEL_PATH.is_file():
            raise ValueError("Model not found. Put your trained best.pt in models/ or use --model.")
        from ultralytics import YOLO
        MODEL = YOLO(str(MODEL_PATH))
    return MODEL


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "app"), **kwargs)

    def log_message(self, fmt, *args):
        if self.path != "/api/detect":
            super().log_message(fmt, *args)

    def send_json(self, obj, status=200):
        data = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/api/status":
            return self.send_json({"model": MODEL_PATH.name, "exists": MODEL_PATH.is_file(), "loaded": MODEL is not None})
        return super().do_GET()

    def do_POST(self):
        # Reject browser requests from unrelated websites to this local server.
        origin = self.headers.get("Origin")
        if origin and urlparse(origin).netloc != self.headers.get("Host"):
            return self.send_json({"error": "Only requests from this app are accepted."}, 403)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 14_000_000:
                return self.send_json({"error": "Request is empty or exceeds 14 MB."}, 413)
            body = json.loads(self.rfile.read(length))
            if self.path == "/api/check":
                return self.send_json(check_circuit(body))
            if self.path != "/api/detect":
                return self.send_json({"error": "Unknown endpoint"}, 404)
            from PIL import Image, ImageOps
            image = Image.open(io.BytesIO(base64.b64decode(body["image"].split(",")[-1], validate=True)))
            if image.width * image.height > 24_000_000:
                raise ValueError("Image exceeds 24 megapixels. Resize it before uploading.")
            image = ImageOps.exif_transpose(image).convert("RGB")
            threshold = max(0.1, min(0.95, float(body.get("confidence", 0.5))))
            started = time.perf_counter()
            with LOCK:
                detector = model()
                result = detector.predict(image, conf=threshold, imgsz=960, iou=0.45, verbose=False)[0]
            detections = []
            if result.boxes is not None:
                for box in result.boxes:
                    detections.append({"class": detector.names[int(box.cls.item())],
                                       "confidence": round(float(box.conf.item()), 3),
                                       "box": [round(float(x), 2) for x in box.xyxy[0].tolist()]})
            self.send_json({"detections": detections, "width": image.width, "height": image.height,
                            "elapsedMs": round((time.perf_counter() - started) * 1000),
                            "classes": list(detector.names.values())})
        except (ValueError, KeyError, TypeError) as exc:
            self.send_json({"error": str(exc)}, 400)
        except Exception as exc:
            self.send_json({"error": f"Detection failed: {exc}"}, 500)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--model", type=Path, default=MODEL_PATH)
    args = parser.parse_args()
    MODEL_PATH = args.model.expanduser().resolve()
    print(f"Breadboard Lab: http://localhost:{args.port}", flush=True)
    print(f"Model: {MODEL_PATH}. Camera frames stay on this computer.", flush=True)
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
