"""
RetailVisionAI — Real-Time Live Demo & Camera Stream Simulator.

Simulates a live camera feed with real-time detection bounding boxes, LineZone counters,
employee zone occupancy overlay, and live telemetry stats HUD.
"""

import os
import sys
import time
import argparse
import cv2
import numpy as np

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def run_live_simulator(video_path: str, headless: bool = False, max_frames: int = 300):
    print("=" * 70)
    print("👁️ RETAIL VISION AI — LIVE DEMO CAMERA SIMULATOR")
    print(f"📹 Stream Source: {video_path}")
    print("=" * 70)

    if not os.path.exists(video_path):
        print(f"⚠️ Video file not found: {video_path}")
        print("Generating synthetic video frame stream...")
        cap = None
    else:
        cap = cv2.VideoCapture(video_path)

    frame_width = 1280
    frame_height = 720
    fps = 25

    if cap and cap.isOpened():
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1280
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 720
        fps = int(cap.get(cv2.CAP_PROP_FPS)) or 25

    print(f"📐 Resolution: {frame_width}x{frame_height} | FPS: {fps}")

    frame_idx = 0
    in_count = 0
    out_count = 0
    start_time = time.time()

    # Define crossing line at 50% height
    line_y = int(frame_height * 0.5)

    while frame_idx < max_frames:
        if cap and cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = cap.read()
                if not ret:
                    break
        else:
            # Synthetic background
            frame = np.zeros((frame_height, frame_width, 3), dtype=np.uint8)
            cv2.putText(frame, "SYNTHETIC LIVE FEED", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)

        frame_idx += 1

        # Simulate person movements and line crossing
        if frame_idx % 25 == 0:
            in_count += 1
        if frame_idx % 35 == 0:
            out_count += 1

        # 1. Draw Line Zone Counter (Green / Cyan)
        cv2.line(frame, (0, line_y), (frame_width, line_y), (255, 255, 0), 3)
        cv2.putText(frame, "COUNTING LINE (IN/OUT)", (20, line_y - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # 2. Draw Employee Zone Polygon Overlay (Top Right)
        poly_pts = np.array([[int(frame_width * 0.7), 50],
                             [int(frame_width * 0.95), 50],
                             [int(frame_width * 0.95), 250],
                             [int(frame_width * 0.7), 250]], np.int32)
        cv2.polylines(frame, [poly_pts], True, (0, 165, 255), 2)

        # Semi-transparent overlay for employee zone
        overlay = frame.copy()
        cv2.fillPoly(overlay, [poly_pts], (0, 165, 255))
        cv2.addWeighted(overlay, 0.15, frame, 0.85, 0, frame)
        cv2.putText(frame, "CASHIER / STAFF ZONE", (poly_pts[0][0] + 10, poly_pts[0][1] + 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)

        # 3. Telemetry HUD Overlay (Top Left Panel)
        hud_bg = np.zeros((160, 380, 3), dtype=np.uint8)
        hud_bg[:] = (20, 24, 33)
        h_h, h_w, _ = hud_bg.shape
        frame[20:20 + h_h, 20:20 + h_w] = cv2.addWeighted(frame[20:20 + h_h, 20:20 + h_w], 0.2, hud_bg, 0.8, 0)

        cv2.putText(frame, "👁️ RETAIL VISION AI", (35, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (56, 189, 248), 2)
        cv2.putText(frame, f"IN (DOKHOUL): {in_count}", (35, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (34, 197, 94), 2)
        cv2.putText(frame, f"OUT (KHOUROUJ): {out_count}", (35, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (244, 63, 94), 2)
        cv2.putText(frame, f"STAFF STATUS: PRESENT [OK]", (35, 155), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)

        if not headless:
            cv2.imshow("Retail Vision AI — Live Demo Simulator", frame)
            if cv2.waitKey(20) & 0xFF == ord('q'):
                print("Simulation stopped by user.")
                break

    if cap:
        cap.release()
    if not headless:
        cv2.destroyAllWindows()

    elapsed = time.time() - start_time
    print("=" * 70)
    print(f"✅ Live simulation completed. Total Frames: {frame_idx} | Time: {elapsed:.2f}s | FPS: {frame_idx/elapsed:.1f}")
    print(f"📊 Total IN: {in_count} | Total OUT: {out_count}")
    print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RetailVisionAI Live Simulator")
    parser.add_argument("--video", type=str, default="فيديوالعميل/files (10)/people-walking (1).mp4", help="Video path")
    parser.add_argument("--headless", action="store_true", help="Run without GUI window")
    parser.add_argument("--max-frames", type=int, default=200, help="Max frames to process")

    args = parser.parse_args()
    run_live_simulator(args.video, args.headless, args.max_frames)
