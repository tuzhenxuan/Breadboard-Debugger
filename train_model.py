from pathlib import Path
from ultralytics import YOLO

folder = Path(__file__).resolve().parent

if __name__ == "__main__":
    model = YOLO("yolo26n.pt")

    model.train(
        data=str(folder / "data.yaml"),
        epochs=50,
        imgsz=640,
        batch=4,
        project=str(folder / "runs"),
        name="breadboard",
    )