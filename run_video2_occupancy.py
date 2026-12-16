"""
RetailVisionAI — Integrated Scenario 1 (Line Counter) & Scenario 7 (Zone Occupancy)
Video 2: videos/15532413_3840_2160_30fps.mp4
Zones (REVISED):
  1. Cashier_Staff_Zone  — foreground center/right (shifted right & up to cover cashiers)
  2. Aisle_Traffic_Zone  — background aisle (extended down to include feet)
  3. Aisle_Entry_Line    — VERTICAL line for left-right traffic counting
Output: outputs/video2_occupancy_result.mp4  (H.264 / yuv420p)
"""

import os
import sys
import subprocess
import cv2
import numpy as np
import imageio_ffmpeg
import supervision as sv

from scenarios.scenario_01_line_counter import LineCounterScenario
from scenarios.scenario_07_zone_occupancy import ZoneOccupancyScenario
from core.detector import RFDetrDetector
from core.tracker import SupervisionTracker

VIDEO_PATH   = "videos/15532413_3840_2160_30fps.mp4"
OUTPUT_PATH  = "outputs/video2_occupancy_result.mp4"
PREVIEW_PATH = "outputs/video2_zones_preview.jpg"

RESIZE_SCALE = 0.5
FRAME_SKIP   = 3


def get_zones(w, h):
    # Aisle: background (top) — extended down to 0.60 to include feet
    aisle = [
        [int(w * 0.20), int(h * 0.03)],
        [int(w * 0.98), int(h * 0.03)],
        [int(w * 0.98), int(h * 0.60)],
        [int(w * 0.20), int(h * 0.60)],
    ]
    # Cashier: foreground center/right — shifted right & up to cover cashiers
    cashier = [
        [int(w * 0.38), int(h * 0.60)],
        [int(w * 0.98), int(h * 0.60)],
        [int(w * 0.98), int(h * 0.97)],
        [int(w * 0.38), int(h * 0.97)],
    ]
    # VERTICAL line across the aisle for left-right traffic
    line = [
        [int(w * 0.60), int(h * 0.03)],
        [int(w * 0.60), int(h * 0.58)],
    ]
    return cashier, aisle, line


def draw_zones(frame, cashier, aisle, line):
    out = frame.copy()
    cv2.polylines(out, [np.array(cashier, np.int32)], True, (0, 255, 255), 3)
    cv2.putText(out, "Cashier_Staff_Zone", (cashier[0][0] + 10, cashier[0][1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
    cv2.polylines(out, [np.array(aisle, np.int32)], True, (255, 255, 0), 3)
    cv2.putText(out, "Aisle_Traffic_Zone", (aisle[0][0] + 10, aisle[0][1] + 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)
    cv2.line(out, tuple(line[0]), tuple(line[1]), (0, 255, 0), 3)
    cv2.putText(out, "Aisle_Entry_Line", (line[0][0] + 10, line[0][1] + 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
    return out


def count_in_zone(zone_obj, detections):
    if detections is None or len(detections) == 0:
        return 0
    return int(zone_obj.trigger(detections=detections).sum())


def main():
    preview_only = "--preview" in sys.argv

    if not os.path.exists(VIDEO_PATH):
        raise FileNotFoundError(f"Cannot find video: {VIDEO_PATH}")

    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {VIDEO_PATH}")

    fps          = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width        = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height       = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    eff_w = int(width  * RESIZE_SCALE)
    eff_h = int(height * RESIZE_SCALE)
    print(f"Source: {width}x{height} @ {fps:.2f} FPS | Frames: {total_frames}")
    print(f"Processing at: {eff_w}x{eff_h} (scale={RESIZE_SCALE}, frame_skip={FRAME_SKIP})")

    cashier, aisle, line = get_zones(eff_w, eff_h)

    # ---------- PREVIEW MODE ----------
    if preview_only:
        ret, frame = cap.read()
        cap.release()
        if not ret:
            raise RuntimeError("Cannot read first frame")
        frame = cv2.resize(frame, (eff_w, eff_h))
        os.makedirs(os.path.dirname(PREVIEW_PATH) or "outputs", exist_ok=True)
        cv2.imwrite(PREVIEW_PATH, draw_zones(frame, cashier, aisle, line))
        print(f"Preview saved: {PREVIEW_PATH}")
        print("Open it, verify zones cover cashiers (yellow) and aisle feet (cyan),")
        print("and the vertical green line crosses the aisle. Then re-run without --preview.")
        return

    # ---------- FULL ANALYSIS ----------
    print("Initializing RF-DETR Detector & ByteTrack Tracker...")
    detector = RFDetrDetector()
    tracker  = SupervisionTracker(frame_rate=int(fps))

    print("Initializing Scenario 1 & Scenario 7...")
    scenario_line      = LineCounterScenario()
    scenario_occupancy = ZoneOccupancyScenario()

    camera_config = {
        "occupancy_zones": [
            {"name": "Cashier_Staff_Zone", "polygon": cashier},
            {"name": "Aisle_Traffic_Zone", "polygon": aisle},
        ],
        "entry_line": {
            "start": line[0],
            "end": line[1],
        },
    }

    scenario_line.initialize(camera_config, fps, eff_w, eff_h)
    scenario_occupancy.initialize(camera_config, fps, eff_w, eff_h)

    box_ann   = sv.BoxAnnotator(thickness=2)
    label_ann = sv.LabelAnnotator(text_scale=0.7, text_thickness=2)

    # Explicit BOTTOM_CENTER anchor = feet
    cashier_zone_obj = sv.PolygonZone(
        polygon=np.array(cashier, np.int32),
        triggering_anchors=(sv.Position.BOTTOM_CENTER,)
    )
    cashier_ann = sv.PolygonZoneAnnotator(
        zone=cashier_zone_obj, color=sv.Color.YELLOW,
        thickness=3, text_thickness=2, text_scale=0.8
    )
    aisle_zone_obj = sv.PolygonZone(
        polygon=np.array(aisle, np.int32),
        triggering_anchors=(sv.Position.BOTTOM_CENTER,)
    )
    aisle_ann = sv.PolygonZoneAnnotator(
        zone=aisle_zone_obj, color=sv.Color.from_hex("#00FFFF"),
        thickness=3, text_thickness=2, text_scale=0.8
    )

    os.makedirs(os.path.dirname(OUTPUT_PATH) or "outputs", exist_ok=True)
    temp_avi = OUTPUT_PATH.replace(".mp4", "_temp.avi")
    writer = cv2.VideoWriter(
        temp_avi, cv2.VideoWriter_fourcc(*"MJPG"), fps, (eff_w, eff_h)
    )

    frame_idx = 0
    analysed  = 0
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
            frame_eff = cv2.resize(frame, (eff_w, eff_h)) if RESIZE_SCALE != 1.0 else frame

            detections = detector.detect(frame_eff)
            tracked    = tracker.update(detections)

            scenario_line.process_frame(frame_eff, frame_idx, ts, tracked)
            scenario_occupancy.process_frame(frame_eff, frame_idx, ts, tracked)

            ann = frame_eff.copy()
            ann = cashier_ann.annotate(scene=ann)
            ann = aisle_ann.annotate(scene=ann)
            cv2.line(ann, tuple(line[0]), tuple(line[1]), (0, 255, 0), 3)
            cv2.putText(ann, "Aisle_Entry_Line", (line[0][0] + 10, line[0][1] + 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

            if len(tracked) > 0 and tracked.tracker_id is not None:
                labels = [f"ID #{tid}" for tid in tracked.tracker_id]
                ann = box_ann.annotate(scene=ann, detections=tracked)
                ann = label_ann.annotate(scene=ann, detections=tracked, labels=labels)

            # Live counts per zone
            c_count = count_in_zone(cashier_zone_obj, tracked)
            a_count = count_in_zone(aisle_zone_obj, tracked)
            cv2.putText(ann, f"Cashier_Staff_Zone: {c_count} persons",
                        (cashier[0][0] + 10, cashier[0][1] - 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
            cv2.putText(ann, f"Aisle_Traffic_Zone: {a_count} persons",
                        (aisle[0][0] + 10, aisle[0][1] + 70),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)

            cv2.putText(
                ann,
                f"Frame {frame_idx}/{total_frames} | Scenario 1 & 7: Occupancy + Line Counter",
                (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2
            )

            writer.write(ann)

            if analysed % 20 == 0:
                print(f"   analysed {analysed} (frame {frame_idx}/{total_frames}) | cashier={c_count} aisle={a_count}")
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
    print("RETAIL VISION AI — VIDEO 2 RESULTS (SCENARIO 1 & 7)")
    print("=" * 60)

    res_line = scenario_line.get_final_results()
    res_occ  = scenario_occupancy.get_final_results()

    print("\nScenario 1 — Line Counter:")
    if res_line:
        for k, v in res_line.items():
            print(f"   {k}: {v}")
    else:
        print("   WARNING: no line counter results.")

    print("\nScenario 7 — Zone Occupancy:")
    if res_occ:
        for z, m in res_occ.items():
            print(f"   Zone: {z}")
            for k, v in m.items():
                print(f"      {k}: {v}")
    else:
        print("   WARNING: no occupancy results — check config key (expected 'occupancy_zones').")
    print("=" * 60)


if __name__ == "__main__":
    main()
