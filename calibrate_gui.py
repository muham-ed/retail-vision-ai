"""
Retail Vision AI - Visual Zone & Line Drawer Calibration GUI
Allows technicians or field installers to interactively draw counting lines
and shelf zones on any camera snapshot using mouse clicks and save coordinates to JSON.
"""

import cv2
import json
import os
import argparse
import numpy as np

# Global variables for drawing state
current_points = []
config_data = {
    "camera_id": "cam_01",
    "counting_lines": [],
    "zones": []
}

mode = "LINE" # or "ZONE"

def mouse_callback(event, x, y, flags, param):
    global current_points, mode
    img_display = param["display_img"]
    base_img = param["base_img"]

    if event == cv2.EVENT_LBUTTONDOWN:
        current_points.append([x, y])
        print(f"Point added: ({x}, {y})")

        # Draw point on display
        cv2.circle(img_display, (x, y), 5, (0, 255, 0), -1)

        if mode == "LINE" and len(current_points) == 2:
            pt1, pt2 = current_points[0], current_points[1]
            cv2.line(img_display, tuple(pt1), tuple(pt2), (0, 0, 255), 3)
            config_data["counting_lines"].append({
                "id": f"line_{len(config_data['counting_lines']) + 1}",
                "start": pt1,
                "end": pt2
            })
            print(f"✅ Line Created: {pt1} -> {pt2}")
            current_points = []

        elif mode == "ZONE" and len(current_points) >= 3:
            # Connect latest segment
            cv2.line(img_display, tuple(current_points[-2]), tuple(current_points[-1]), (255, 165, 0), 2)

    cv2.imshow("Retail Vision AI - Zone & Line Calibrator", img_display)


def main():
    parser = argparse.ArgumentParser(description="Visual Zone Calibrator for Retail Vision AI")
    parser.add_argument("--image", type=str, default="outputs/frame_400_sample.jpg", help="Path to sample camera frame or video")
    parser.add_argument("--output", type=str, default="config/camera_calib.json", help="Path to output JSON")
    args = parser.parse_args()

    # Load image or sample frame
    if os.path.exists(args.image):
        base_img = cv2.imread(args.image)
    else:
        # Generate dummy frame if not found
        base_img = np.zeros((720, 1280, 3), dtype=np.uint8)
        cv2.putText(base_img, "Camera Live Feed Sample (1280x720)", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    display_img = base_img.copy()
    param = {"base_img": base_img, "display_img": display_img}

    cv2.namedWindow("Retail Vision AI - Zone & Line Calibrator")
    cv2.setMouseCallback("Retail Vision AI - Zone & Line Calibrator", mouse_callback, param)

    print("\n" + "="*60)
    print("🎨 Retail Vision AI - Interactive Calibration GUI")
    print("="*60)
    print(" [L] -> Switch to LINE mode (Click 2 points to create In/Out Line)")
    print(" [Z] -> Switch to ZONE mode (Click polygon points, then press [C] to Close)")
    print(" [S] -> SAVE configuration to JSON file")
    print(" [R] -> RESET canvas")
    print(" [Q] -> QUIT")
    print("="*60 + "\n")

    global mode, current_points
    while True:
        # Draw UI overlay status
        status_text = f"Mode: {mode} | Points in buffer: {len(current_points)}"
        cv2.rectangle(display_img, (0, 0), (600, 40), (20, 20, 20), -1)
        cv2.putText(display_img, status_text, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        cv2.imshow("Retail Vision AI - Zone & Line Calibrator", display_img)
        key = cv2.waitKey(20) & 0xFF

        if key == ord('q'):
            break
        elif key == ord('l'):
            mode = "LINE"
            current_points = []
            print("Switched to LINE mode.")
        elif key == ord('z'):
            mode = "ZONE"
            current_points = []
            print("Switched to ZONE mode.")
        elif key == ord('c') and mode == "ZONE":
            if len(current_points) >= 3:
                # Close polygon
                cv2.line(display_img, tuple(current_points[-1]), tuple(current_points[0]), (255, 165, 0), 2)
                config_data["zones"].append({
                    "id": f"zone_{len(config_data['zones']) + 1}",
                    "polygon": list(current_points)
                })
                print(f"✅ Closed Zone polygon with {len(current_points)} vertices.")
                current_points = []
        elif key == ord('r'):
            display_img = base_img.copy()
            param["display_img"] = display_img
            current_points = []
            config_data["counting_lines"] = []
            config_data["zones"] = []
            print("Canvas reset.")
        elif key == ord('s'):
            os.makedirs(os.path.dirname(args.output), exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump(config_data, f, indent=4)
            print(f"🎉 Configuration successfully saved to: {args.output}")

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
