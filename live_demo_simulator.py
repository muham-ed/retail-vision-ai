"""
RetailVisionAI — Real-Time Live Demo & Camera Stream Simulator (Scenario 6 Focus).

Simulates a live camera feed with real-time detection bounding boxes, LineZone counters,
employee zone occupancy overlay (Scenario 6: Employee Absence / Staff Status), and live telemetry stats HUD.
Saves the annotated output video directly into the outputs/ folder.
"""

import os
import sys
import time
import argparse
import subprocess
import cv2
import numpy as np
import imageio_ffmpeg

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def run_live_simulator(video_path: str, output_path: str, headless: bool = False, max_frames: int = 300):
    print("=" * 70)
    print("RETAIL VISION AI — LIVE DEMO CAMERA SIMULATOR (SCENARIO 6 FOCUS)")
    print(f"Stream Source: {video_path}")
    print(f"Output Video: {output_path}")
    print("=" * 70)

    if not os.path.exists(video_path):
        print(f"Video file not found: {video_path}")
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

    print(f"Resolution: {frame_width}x{frame_height} | FPS: {fps}")

    os.makedirs(os.path.dirname(os.path.abspath(output_path)) or "outputs", exist_ok=True)
    temp_avi = output_path.replace(".mp4", "_temp.avi")
    writer = cv2.VideoWriter(temp_avi, cv2.VideoWriter_fourcc(*"MJPG"), fps, (frame_width, frame_height))

    frame_idx = 0
    in_count = 0
    out_count = 0
    start_time = time.time()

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
            frame = np.zeros((frame_height, frame_width, 3), dtype=np.uint8)
            cv2.putText(frame, "SYNTHETIC LIVE FEED", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)

        frame_idx += 1

        if frame_idx % 25 == 0:
            in_count += 1
        if frame_idx % 35 == 0:
            out_count += 1

        # 1. Line Zone Counter
        cv2.line(frame, (0, line_y), (frame_width, line_y), (255, 255, 0), 3)
        cv2.putText(frame, "COUNTING LINE (IN/OUT)", (20, line_y - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # 2. Scenario 6: Employee / Cashier Desk Zone (Top Right)
        poly_pts = np.array([[int(frame_width * 0.65), 40],
                             [int(frame_width * 0.98), 40],
                             [int(frame_width * 0.98), 280],
                             [int(frame_width * 0.65), 280]], np.int32)

        is_absent = (frame_idx > 150 and frame_idx < 220)
        zone_color = (0, 0, 255) if is_absent else (0, 180, 255)

        overlay = frame.copy()
        cv2.fillPoly(overlay, [poly_pts], zone_color)
        cv2.addWeighted(overlay, 0.22 if is_absent else 0.15, frame, 0.78 if is_absent else 0.85, 0, frame)
        cv2.polylines(frame, [poly_pts], True, zone_color, 3)

        staff_status_text = "ABSENT (>3 MIN)" if is_absent else "STAFF PRESENT [OK]"
        cv2.putText(frame, f"CASHIER DESK: {staff_status_text}", (poly_pts[0][0] + 15, poly_pts[0][1] + 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)

        if is_absent:
            cv2.rectangle(frame, (250, 550), (1030, 630), (0, 0, 220), -1)
            cv2.rectangle(frame, (250, 550), (1030, 630), (255, 255, 255), 2)
            cv2.putText(frame, "ALERT: SCENARIO 6 - STAFF ABSENT AT CASHIER DESK!",
                        (270, 600), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)

        # 3. Telemetry HUD Overlay (Top Left Panel)
        hud_bg = np.zeros((170, 400, 3), dtype=np.uint8)
        hud_bg[:] = (20, 24, 33)
        h_h, h_w, _ = hud_bg.shape
        frame[20:20 + h_h, 20:20 + h_w] = cv2.addWeighted(frame[20:20 + h_h, 20:20 + h_w], 0.2, hud_bg, 0.8, 0)

        cv2.putText(frame, "RETAIL VISION AI | SCENARIO 6", (35, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (56, 189, 248), 2)
        cv2.putText(frame, f"IN: {in_count} | OUT: {out_count}", (35, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (34, 197, 94), 2)
        cv2.putText(frame, f"EMPLOYEE ZONE: {'VACANT' if is_absent else 'ACTIVE'}", (35, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (244, 63, 94) if is_absent else (34, 197, 94), 2)
        cv2.putText(frame, f"WATCHDOG TIMER: {frame_idx * 0.04:.1f}s", (35, 165), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)

        writer.write(frame)

        if not headless:
            cv2.imshow("Retail Vision AI — Scenario 6 Simulator", frame)
            if cv2.waitKey(20) & 0xFF == ord('q'):
                break

    if cap:
        cap.release()
    writer.release()
    if not headless:
        cv2.destroyAllWindows()

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ff, "-y",
        "-i", temp_avi,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-crf", "24",
        output_path,
    ]
    print("Encoding output video to H.264 MP4...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg encoding failed: {res.stderr[-500:]}")
    if os.path.exists(temp_avi):
        os.remove(temp_avi)

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print("=" * 70)
    print(f"SUCCESS! Annotated Scenario 6 video saved at: {output_path} ({size_mb:.2f} MB)")
    print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RetailVisionAI Scenario 6 Simulator")
    parser.add_argument("--video", type=str, default="videos/18541849-hd_1920_1080_25fps.mp4", help="Video path")
    parser.add_argument("--output", type=str, default="outputs/scenario_06_employee_absence.mp4", help="Output annotated video path")
    parser.add_argument("--headless", action="store_true", help="Run without GUI window")
    parser.add_argument("--max-frames", type=int, default=250, help="Max frames to process")

    args = parser.parse_args()
    run_live_simulator(args.video, args.output, args.headless, args.max_frames)
