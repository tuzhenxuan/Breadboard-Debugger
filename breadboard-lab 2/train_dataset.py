"""Train with this dataset's class map, never the old eight-class YAML."""
import argparse
import json
from pathlib import Path

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parent.parent / "breadboard-500")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--device", default=None, help="For example cpu or mps; leave unset for automatic selection")
    parser.add_argument("--model", default="yolo26n.pt")
    args = parser.parse_args()
    import yaml
    from ultralytics import YOLO
    root = args.data.expanduser().resolve()
    source = root / "data.yaml"
    if not source.is_file():
        parser.error(f"Missing {source}. Pass --data with the extracted dataset folder.")
    config = yaml.safe_load(source.read_text())
    config["path"] = str(root)
    resolved = root / "data-local.yaml"
    resolved.write_text(yaml.safe_dump(config, sort_keys=False))
    settings = dict(data=str(resolved), epochs=args.epochs, imgsz=960, batch=4,
                    project=str(Path(__file__).resolve().parent / "training-runs"), name="breadboard500",
                    hsv_h=0.01, hsv_s=0.25, hsv_v=0.25, degrees=5, workers=2)
    if args.device:
        settings["device"] = args.device
    result = YOLO(args.model).train(**settings)
    print("Training finished. Evaluate on the held-out test split before replacing models/best.pt.")
    print("Results:", result.save_dir)
