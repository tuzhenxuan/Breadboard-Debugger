from pathlib import Path
import cv2
from ultralytics import YOLO

folder = Path(__file__).resolve().parent
model = YOLO(
    str(folder / "runs/breadboard-5/weights/best.pt")
)

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    raise RuntimeError("Cannot open camera. Check camera permissions.")

try:
    while True:
        success, frame = camera.read()
        if not success:
            break

        results = model.predict(
            frame,
            conf=0.4,
            imgsz=640,
            verbose=False,
        )

        annotated = results[0].plot()
        cv2.imshow("Breadboard detector - Q to quit", annotated)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    camera.release()
    cv2.destroyAllWindows()