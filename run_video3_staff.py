"""
RetailVisionAI — Scenario 6 (Employee Absence / Staff Presence Monitoring)
Video 3: videos/18541849-hd_1920_1080_25fps.mp4
Zone: Cashier_Desk_Zone  (REVISED — extended to bottom edge of frame)
Output: outputs/video3_staff_presence_result.mp4  (H.264 / yuv420p — WMP compatible)
"""

import os
import sys
import subprocess
import cv2
import numpy as np
import imageio_ffmpeg
import supervision as sv

from scenarios.scenario_06_employee_absence import EmployeeAbsenceScenario
from core.detector import RFDetrDetector
from core.tracker import SupervisionTracker

VIDEO_PATH   = "videos/18541849-hd_1920_1080_25fps.mp4"
OUTPUT_PATH  = "outputs/video3_staff_presence_result.mp4"
PREVIEW_PATH = "outputs/video3_zone_preview.jpg"

EMPLOYEE_THRESHOLD_SEC = 2.0
FRAME_SKIP = 2


def get_zone(w, h):
    """Cashier desk zone — WIDE, reaching the bottom edge so feet anchor stays inside."""
    return [
        [int(w * 0.05), int(h * 0.30)],
        [int(w * 0.95), int(h * 0.30)],
        [int(w * 0.95), int(h * 1.00)],
        [int(w * 0.05), int(h * 1.00)],
    ]


def draw_zone(frame, zone):
    out = frame.copy()
    cv2.polylines(out, [np.array(zone, np.int32)], True, (0, 255, 255), 3)
    cv2.putText(out, "Cashier_Desk_Zone", (zone[0][0] + 10, zone[0][1] + 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
    return out


def try_set_threshold(scenario, value):
    for attr in ("employee_threshold_sec", "staff_threshold_sec",
                 "presence_threshold_sec", "threshold_sec"):
        if hasattr(scenario, attr):
            try:
                setattr(scenario, attr, value)
                print(f"[OK] Set {attr} = {value}s")
                return True
            except Exception as e:
                print(f"[WARN] Could not set {attr}: {e}")
    print("[WARN] No known threshold attribute found on scenario.")
    return False


def main():
    preview_only = "--preview" in sys.argv

    if not os.path.exists(VIDEO_PATH):
        raise FileNotFoundError(f"Cannot find video: {VIDEO_PATH}")

    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {VIDEO_PATH}")

    fps          = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width        = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height       = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration     = total_frames / fps
    print(f"Source: {width}x{height} @ {fps:.2f} FPS | Frames: {total_frames} | Duration: {duration:.2f}s")

    zone = get_zone(width, height)

    if preview_only:
        ret, frame = cap.read()
        cap.release()
        if not ret:
            raise RuntimeError("Cannot read first frame")
        os.makedirs(os.path.dirname(PREVIEW_PATH) or "outputs", exist_ok=True)
        cv2.imwrite(PREVIEW_PATH, draw_zone(frame, zone))
        print(f"Preview saved: {PREVIEW_PATH}")
        return

    print("Initializing RF-DETR Detector & ByteTrack Tracker...")
    detector = RFDetrDetector()
    tracker  = SupervisionTracker(frame_rate=int(fps))

    print("Initializing Scenario 6 (Employee Absence / Staff Presence)...")
    scenario = EmployeeAbsenceScenario()
    try_set_threshold(scenario, EMPLOYEE_THRESHOLD_SEC)

    camera_config = {
        "employee_zones": [
            {"name": "Cashier_Desk_Zone", "polygon": zone}
        ]
    }
    scenario.initialize(camera_config, fps, width, height)

    box_ann   = sv.BoxAnnotator(thickness=2)
    label_ann = sv.LabelAnnotator(text_scale=0.7, text_thickness=2)

    zone_obj = sv.PolygonZone(
        polygon=np.array(zone, np.int32),
        triggering_anchors=(sv.Position.BOTTOM_CENTER,)
    )
    zone_ann = sv.PolygonZoneAnnotator(
        zone=zone_obj, color=sv.Color.YELLOW,
        thickness=3, text_thickness=2, text_scale=0.8
    )

    os.makedirs(os.path.dirname(OUTPUT_PATH) or "outputs", exist_ok=True)
    temp_avi = OUTPUT_PATH.replace(".mp4", "_temp.avi")
    writer = cv2.VideoWriter(temp_avi, cv2.VideoWriter_fourcc(*"MJPG"), fps, (width, height))

    frame_idx = 0
    analysed  = 0
    present_frames = 0
    absent_frames  = 0
    max_watchdog   = 0.0
    first_present_ts = None
    last_present_ts  = None

    print("Processing...")

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame_idx += 1
            if frame_idx % FRAME_SKIP != 0:
                continue

            analysed += 1
            ts = frame_idx / fps

            detections = detector.detect(frame)
            tracked    = tracker.update(detections)

            scenario.process_frame(frame, frame_idx, ts, tracked)

            in_zone_count = 0
            if len(tracked) > 0:
                mask = zone_obj.trigger(detections=tracked)
                in_zone_count = int(mask.sum())

            if in_zone_count > 0:
                present_frames += 1
                if first_present_ts is None:
                    first_present_ts = ts
                last_present_ts = ts
                watchdog_sec = 0.0
                status = "STAFF PRESENT [OK]"
            else:
                absent_frames += 1
                watchdog_sec = (ts - last_present_ts) if last_present_ts is not None else ts
                if watchdog_sec > max_watchdog:
                    max_watchdog = watchdog_sec
                status = "STAFF ABSENT"

            ann = frame.copy()
            ann = zone_ann.annotate(scene=ann)

            if len(tracked) > 0 and tracked.tracker_id is not None:
                labels = [f"ID #{tid}" for tid in tracked.tracker_id]
                ann = box_ann.annotate(scene=ann, detections=tracked)
                ann = label_ann.annotate(scene=ann, detections=tracked, labels=labels)

            status_color = (0, 200, 0) if in_zone_count > 0 else (0, 0, 255)
            cv2.putText(ann, status, (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, status_color, 3)
            cv2.putText(ann, f"Watchdog: {watchdog_sec:.2f}s", (20, 95),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            cv2.putText(ann, f"Persons in zone: {in_zone_count}", (20, 135),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            cv2.putText(ann, f"Frame {frame_idx}/{total_frames}",
                        (20, height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)

            writer.write(ann)

            if analysed % 10 == 0:
                print(f"   analysed {analysed} (frame {frame_idx}/{total_frames}) | {status} | watchdog {watchdog_sec:.2f}s")
    finally:
        cap.release()
        writer.release()

    print("Encoding to H.264 MP4 (yuv420p)...")
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, "-y", "-i", temp_avi, "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-crf", "24", OUTPUT_PATH]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed: {res.stderr[-500:]}")
    if os.path.exists(temp_avi):
        os.remove(temp_avi)

    size_mb = os.path.getsize(OUTPUT_PATH) / (1024 * 1024)
    print(f"SUCCESS! Video saved: {OUTPUT_PATH} ({size_mb:.2f} MB)")

    print("\n" + "=" * 60)
    print("RETAIL VISION AI — VIDEO 3 RESULTS (SCENARIO 6: STAFF PRESENCE)")
    print("=" * 60)

    total_analysed = present_frames + absent_frames
    presence_pct = (present_frames / total_analysed * 100) if total_analysed else 0.0
    print(f"\nPresence summary (independent check):")
    print(f"   Analysed frames:     {total_analysed}")
    print(f"   Present frames:      {present_frames}  ({presence_pct:.1f}%)")
    print(f"   Absent frames:       {absent_frames}")
    print(f"   Max watchdog time:   {max_watchdog:.2f}s")
    print(f"   First seen at:       {first_present_ts if first_present_ts is not None else 'N/A'}")
    verdict = "STAFF PRESENT [OK]" if presence_pct > 50 else "MOSTLY ABSENT"
    print(f"   Verdict:             {verdict}")

    print("\nScenario 6 (internal results):")
    results = scenario.get_final_results()
    if results:
        for z, m in results.items():
            print(f"   Zone: {z}")
            for k, v in m.items():
                print(f"      {k}: {v}")
    else:
        print("   No internal results returned — check config key (expected 'employee_zones').")
    print("=" * 60)


if __name__ == "__main__":
    main()
