from pathlib import Path
import cv2

folder = Path(__file__).resolve().parent

image_path = folder / "images" / "BreadboardWithResistor-s-1_png.rf.06fa071724d85c44b7c8494967441080.jpg"
label_path = folder / "labels" / f"{image_path.stem}.txt"

image = cv2.imread(str(image_path))
if image is None:
    raise FileNotFoundError(f"Cannot open image: {image_path}")

if not label_path.exists():
    raise FileNotFoundError(f"Cannot find labels: {label_path}")

height, width = image.shape[:2]

for line in label_path.read_text().splitlines():
    if not line.strip():
        continue

    class_id, cx, cy, bw, bh = map(float, line.split())

    x1 = round((cx - bw / 2) * width)
    y1 = round((cy - bh / 2) * height)
    x2 = round((cx + bw / 2) * width)
    y2 = round((cy + bh / 2) * height)

    cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
    cv2.putText(
        image,
        f"Class {int(class_id)}",
        (x1, max(20, y1 - 5)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2,
    )

cv2.imshow("Labels", image)
cv2.waitKey(0)
cv2.destroyAllWindows()