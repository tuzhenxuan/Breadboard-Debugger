import argparse
from collections import deque
from time import perf_counter

import cv2


def main():
    parser = argparse.ArgumentParser(description="OpenCV webcam preview at 12 FPS")
    parser.add_argument("--camera", type=int, default=0, help="Camera index; default: 0")
    args = parser.parse_args()

    target_fps = 12
    period = 1.0 / target_fps
    window = "Webcam - 12 FPS target - Q to quit"
    camera = cv2.VideoCapture(args.camera)

    try:
        if not camera.isOpened():
            raise RuntimeError(
                "Cannot open the webcam. Allow camera access for your terminal "
                "in macOS System Settings > Privacy & Security > Camera. "
                "Close other camera apps, or try --camera 1."
            )

        # Camera drivers may ignore this request; the loop also paces the preview.
        camera.set(cv2.CAP_PROP_FPS, target_fps)
        cv2.namedWindow(window, cv2.WINDOW_NORMAL)
        times = deque(maxlen=24)
        deadline = perf_counter()
        print("Webcam running. Target: 12 FPS. Press Q or Escape in the preview to stop.")

        while True:
            success, frame = camera.read()
            if not success:
                raise RuntimeError("The webcam stopped returning frames.")

            now = perf_counter()
            times.append(now)
            fps = (len(times) - 1) / (times[-1] - times[0]) if len(times) > 1 else 0.0
            label = f"Target: 12 FPS | Actual: {fps:.1f} FPS" if fps else "Target: 12 FPS"
            cv2.putText(
                frame, label, (15, 30), cv2.FONT_HERSHEY_SIMPLEX,
                0.65, (0, 255, 0), 2, cv2.LINE_AA,
            )
            cv2.imshow(window, frame)

            deadline += period
            remaining = deadline - perf_counter()
            # waitKey keeps the window responsive while waiting for the next frame.
            key = cv2.waitKey(max(1, round(remaining * 1000))) & 0xFF
            if key in (ord("q"), ord("Q"), 27):
                break
            if cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
                break
            if remaining < 0:
                # Avoid trying to catch up with bursts when capture is slower.
                deadline = perf_counter()
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except RuntimeError as error:
        raise SystemExit(str(error))
