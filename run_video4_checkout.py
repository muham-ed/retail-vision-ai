"""
RetailVisionAI — Scenario 10 (Cashier Conversion / Active Checkout Monitoring)
Video 4: videos/16698834_1920_1080_60fps.mp4
Zones (REVISED):
  1. Cashier_POS_Zone        (right: x 0.45-0.99, y 0.05-1.00)
  2. Customer_Checkout_Zone  (left:  x 0.00-0.45, y 0.05-1.00)
Anchor: CENTER + BOTTOM_CENTER for cashier (may be blocked behind counter)
Output: outputs/video4_checkout_result.mp4  (H.264 / yuv420p)
"""

import os
import sys
import subprocess
import cv2
import numpy as np
import imageio_ffmpeg
import supervision as sv

from scenarios.scenario_10_cashier_conversion import CashierConversionScenario
from core.detector import RFDetrDetector
from core.tracker import SupervisionTracker

VIDEO_PATH   = "videos/16698834_1920_1080_60fps.mp4"
OUTPUT_PATH  = "outputs/video4_checkout_result.mp4"
PREVIEW_PATH = "outputs/video4_zones_preview.jpg"

FRAME_SKIP = 5


def get_zones(w, h):
    cashier_pos = [
        [int(w * 0.45), int(h * 0.05)],
        [int(w * 0.99), int(h * 0.05)],
        [int(w * 0.99), int(h * 1.00)],
        [int(w * 0.45), int(h * 1.00)],
    ]
    customer_zone = [
        [int(w * 0.00), int(h * 0.05)],
        [int(w * 0.45), int(h * 0.05)],
        [int(w * 0.45), int(h * 1.00)],
        [int(w * 0.00), int(h * 1.00)],
    ]
    return cashier_pos, customer_zone


def draw_zones(frame, cashier_pos, customer_zone):
    out = frame.copy()
    cv2.polylines(out, [np.array(cashier_pos, np.int32)], True, (0, 255, 255), 3)
    cv2.putText(out, "Cashier_POS_Zone", (cashier_pos[0][0] + 10, cashier_pos[0][1] + 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
    cv2.polylines(out, [np.array(customer_zone, np.int32)], True, (255, 255, 0), 3)
    cv2.putText(out, "Customer_Checkout_Zone", (customer_zone[0][0] + 10, customer_zone[0][1] + 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)
    return out


def count_zone(zone_obj, detections):
    if detections is None or len(detections) == 0:
        return 0
    try:
        return int(zone_obj.trigger(detections=detections).sum())
    except Exception:
        return 0


def main():
    preview_only = "--preview" in sys.argv

    if not os.path.exists(VIDEO_PATH):
        raise FileNotFoundError(f"Cannot find video: {VIDEO_PATH}")

    cap = cv2.VideoCapture(VIDEO_PATH)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {VIDEO_PATH}")

    fps          = cap.get(cv2.CAP_PROP_FPS) or 60.0
    width        = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height       = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration     = total_frames / fps if fps else 0
    print(f"Source: {width}x{height} @ {fps:.2f} FPS | Frames: {total_frames} | Duration: {duration:.2f}s")

    cashier_pos, customer_zone = get_zones(width, height)

    # ---------- PREVIEW MODE ----------
    if preview_only:
        ret, frame = cap.read()
        cap.release()
        if not ret:
            raise RuntimeError("Cannot read first frame")
        os.makedirs(os.path.dirname(PREVIEW_PATH) or "outputs", exist_ok=True)
        cv2.imwrite(PREVIEW_PATH, draw_zones(frame, cashier_pos, customer_zone))
        print(f"Preview saved: {PREVIEW_PATH}")
        print("Verify: yellow covers cashier (right), cyan covers customer (left).")
        print("Then re-run without --preview.")
        return

    # ---------- FULL ANALYSIS ----------
    print("Initializing RF-DETR Detector & ByteTrack Tracker...")
    detector = RFDetrDetector()
    tracker  = SupervisionTracker(frame_rate=int(fps))

    print("Initializing Scenario 10 (Cashier Conversion)...")
    scenario = CashierConversionScenario()

    camera_config = {
        "cashier_zones": [
            {"name": "Cashier_POS_Zone", "polygon": cashier_pos},
        ],
        "checkout_zones": [
            {"name": "Customer_Checkout_Zone", "polygon": customer_zone},
        ],
        "conversion_zones": [
            {"name": "Cashier_POS_Zone", "polygon": cashier_pos},
            {"name": "Customer_Checkout_Zone", "polygon": customer_zone},
        ],
        "zones": [
            {"name": "Cashier_POS_Zone", "polygon": cashier_pos},
            {"name": "Customer_Checkout_Zone", "polygon": customer_zone},
        ],
    }

    try:
        scenario.initialize(camera_config, fps, width, height)
        print("[OK] Scenario 10 initialized.")
    except Exception as e:
        print(f"[WARN] scenario.initialize raised: {e}")
        print("[WARN] Continuing with independent zone detection only.")

    box_ann   = sv.BoxAnnotator(thickness=2)
    label_ann = sv.LabelAnnotator(text_scale=0.7, text_thickness=2)

    # Cashier anchor: CENTER + BOTTOM_CENTER (cashier may be blocked behind counter)
    cashier_obj = sv.PolygonZone(
        polygon=np.array(cashier_pos, np.int32),
        triggering_anchors=(sv.Position.CENTER, sv.Position.BOTTOM_CENTER)
    )
    cashier_ann = sv.PolygonZoneAnnotator(
        zone=cashier_obj, color=sv.Color.YELLOW,
        thickness=3, text_thickness=2, text_scale=0.8
    )
    customer_obj = sv.PolygonZone(
        polygon=np.array(customer_zone, np.int32),
        triggering_anchors=(sv.Position.BOTTOM_CENTER,)
    )
    customer_ann = sv.PolygonZoneAnnotator(
        zone=customer_obj, color=sv.Color.from_hex("#00FFFF"),
        thickness=3, text_thickness=2, text_scale=0.8
    )

    os.makedirs(os.path.dirname(OUTPUT_PATH) or "outputs", exist_ok=True)
    temp_avi = OUTPUT_PATH.replace(".mp4", "_temp.avi")
    writer = cv2.VideoWriter(
        temp_avi, cv2.VideoWriter_fourcc(*"MJPG"), fps, (width, height)
    )

    frame_idx = 0
    analysed  = 0
    active_checkout_frames = 0
    total_checkout_events  = 0
    in_event = False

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

            try:
                scenario.process_frame(frame, frame_idx, ts, tracked)
            except Exception as e:
                print(f"[WARN] scenario.process_frame raised at frame {frame_idx}: {e}")

            ann = frame.copy()
            ann = cashier_ann.annotate(scene=ann)
            ann = customer_ann.annotate(scene=ann)

            if len(tracked) > 0 and tracked.tracker_id is not None:
                labels = [f"ID #{tid}" for tid in tracked.tracker_id]
                ann = box_ann.annotate(scene=ann, detections=tracked)
                ann = label_ann.annotate(scene=ann, detections=tracked, labels=labels)

            c_in    = count_zone(cashier_obj, tracked)
            cust_in = count_zone(customer_obj, tracked)

            is_active = (c_in > 0 and cust_in > 0)
            if is_active:
                active_checkout_frames += 1
                if not in_event:
                    total_checkout_events += 1
                    in_event = True
            else:
                in_event = False

            status_text  = "ACTIVE CHECKOUT" if is_active else "IDLE"
            status_color = (0, 200, 0) if is_active else (0, 140, 255)
            cv2.putText(ann, status_text, (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, status_color, 3)
            cv2.putText(ann, f"Cashier_POS_Zone: {c_in} persons",
                        (20, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (0, 255, 255), 2)
            cv2.putText(ann, f"Customer_Checkout_Zone: {cust_in} persons",
                        (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 0), 2)
            cv2.putText(ann, f"Checkout events: {total_checkout_events}",
                        (20, 165), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 255), 2)
            cv2.putText(ann, f"Frame {frame_idx}/{total_frames}",
                        (20, height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (200, 200, 200), 2)

            writer.write(ann)

            if analysed % 10 == 0:
                print(f"   analysed {analysed} (frame {frame_idx}/{total_frames}) | "
                      f"cashier={c_in} customer={cust_in} active={is_active}")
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
    print("RETAIL VISION AI — VIDEO 4 RESULTS (SCENARIO 10: CHECKOUT)")
    print("=" * 60)

    print("\nIndependent active-checkout metrics:")
    print(f"   Analysed frames:         {analysed}")
    print(f"   Active checkout frames:  {active_checkout_frames}")
    print(f"   Checkout events:         {total_checkout_events}")
    pct = (active_checkout_frames / analysed * 100) if analysed else 0
    print(f"   Active %:                {pct:.1f}%")

    try:
        results = scenario.get_final_results()
    except Exception as e:
        print(f"[WARN] scenario.get_final_results raised: {e}")
        results = None

    print("\nScenario 10 (internal results):")
    if results:
        try:
            for k, v in results.items():
                print(f"   {k}: {v}")
        except Exception:
            print(f"   {results}")
    else:
        print("   (empty or unavailable — check config keys in scenario_10_cashier_conversion.py)")
    print("=" * 60)


if __name__ == "__main__":
    main()
