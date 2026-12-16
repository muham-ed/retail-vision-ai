"""
RetailVisionAI — Integrated Scenario 4 (Queue Length) & Scenario 5 (Queue Wait Time) Analyzer.
Runs real RF-DETR detection + ByteTrack tracking on video 14936143 to measure queue length and customer wait times.
Encodes output to H.264 (yuv420p) for 100% Windows Media Player & WhatsApp compatibility.
"""

import os
import subprocess
import cv2
import numpy as np
import imageio_ffmpeg
import supervision as sv
from scenarios.scenario_04_queue_length import QueueLengthScenario
from scenarios.scenario_05_queue_wait_time import QueueWaitTimeScenario
from core.detector import RFDetrDetector
from core.tracker import SupervisionTracker


def main():
    video_path = "videos/14936143-hd_1920_1080_24fps.mp4"
    output_path = "outputs/queue_analysis_result.mp4"

    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Cannot find video file: {video_path}")

    print("Initializing RF-DETR Detector & ByteTrack Tracker...")
    detector = RFDetrDetector()
    tracker = SupervisionTracker(frame_rate=24)

    print("Initializing Queue Scenarios 4 & 5...")
    scenario_queue_length = QueueLengthScenario()
    scenario_queue_wait = QueueWaitTimeScenario()

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"Cannot open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    queue_polygon = [
        [int(width * 0.45), int(height * 0.20)],
        [int(width * 0.95), int(height * 0.20)],
        [int(width * 0.95), int(height * 0.85)],
        [int(width * 0.45), int(height * 0.85)],
    ]

    camera_config = {
        "queue_zones": [
            {
                "name": "Express_Counter_Queue",
                "polygon": queue_polygon
            }
        ]
    }

    print(f"Video Info: {width}x{height} @ {fps:.2f} FPS | Total Frames: {total_frames}")

    scenario_queue_length.initialize(camera_config, fps, width, height)
    scenario_queue_wait.initialize(camera_config, fps, width, height)

    box_annotator = sv.BoxAnnotator(thickness=2)
    label_annotator = sv.LabelAnnotator(text_scale=0.6, text_thickness=1)

    queue_zone = sv.PolygonZone(polygon=np.array(queue_polygon, dtype=np.int32))
    zone_annotator = sv.PolygonZoneAnnotator(
        zone=queue_zone,
        color=sv.Color.RED,
        thickness=2,
        text_thickness=1,
        text_scale=0.6
    )

    os.makedirs(os.path.dirname(output_path) or "outputs", exist_ok=True)
    temp_avi = output_path.replace(".mp4", "_temp.avi")
    fourcc = cv2.VideoWriter_fourcc(*"MJPG")
    out = cv2.VideoWriter(temp_avi, fourcc, fps, (width, height))

    frame_idx = 0
    frame_skip = 2
    print("Processing frames with Scenario 4 & 5 (optimized H.264 pipeline)...")

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame_idx += 1
            if frame_idx % frame_skip != 0:
                continue

            timestamp_sec = frame_idx / fps

            detections = detector.detect(frame)
            tracked_detections = tracker.update(detections)

            scenario_queue_length.process_frame(frame, frame_idx, timestamp_sec, tracked_detections)
            scenario_queue_wait.process_frame(frame, frame_idx, timestamp_sec, tracked_detections)

            annotated_frame = frame.copy()
            annotated_frame = zone_annotator.annotate(scene=annotated_frame)

            if len(tracked_detections) > 0 and tracked_detections.tracker_id is not None:
                labels = [f"ID #{tid}" for tid in tracked_detections.tracker_id]
                annotated_frame = box_annotator.annotate(scene=annotated_frame, detections=tracked_detections)
                annotated_frame = label_annotator.annotate(scene=annotated_frame, detections=tracked_detections, labels=labels)

            cv2.putText(
                annotated_frame,
                f"Frame: {frame_idx}/{total_frames} | Scenario 4 & 5: Queue Analysis",
                (30, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            out.write(annotated_frame)

            if frame_idx % 50 == 0:
                print(f"   Processed {frame_idx}/{total_frames} frames...")
    finally:
        cap.release()
        out.release()

    # Encode with FFmpeg H.264 (yuv420p) for 100% Windows Media Player compatibility
    print("Encoding output video to H.264 MP4 (yuv420p) for Windows Media Player compatibility...")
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
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg encoding failed: {res.stderr[-500:]}")
    if os.path.exists(temp_avi):
        os.remove(temp_avi)

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"SUCCESS! Fully Compatible Video Saved: {output_path} ({size_mb:.2f} MB)")

    results_length = scenario_queue_length.get_final_results()
    results_wait = scenario_queue_wait.get_final_results()

    print("\n" + "=" * 60)
    print("📊 RETAIL VISION AI — QUEUE ANALYSIS RESULTS (SCENARIO 4 & 5)")
    print("=" * 60)

    print("\n🔹 Scenario 4: Queue Length Metrics:")
    if results_length:
        for zone_name, metrics in results_length.items():
            print(f"   Zone: {zone_name}")
            print(f"   - Average Queue Length: {metrics.get('average_queue_length', 0):.2f} persons")
            print(f"   - Maximum Queue Length: {metrics.get('maximum_queue_length', 0)} persons")
            print(f"   - 90th Percentile Length: {metrics.get('90th_percentile_queue_length', 0):.2f} persons")
            print(f"   - Total Samples (Frames): {metrics.get('samples_count', 0)}")

    print("\n🔹 Scenario 5: Queue Wait Time Metrics:")
    if results_wait:
        for zone_name, metrics in results_wait.items():
            print(f"   Zone: {zone_name}")
            print(f"   - Average Wait Time: {metrics.get('average_wait_time_seconds', 0):.2f} sec")
            print(f"   - Maximum Wait Time: {metrics.get('maximum_wait_time_seconds', 0):.2f} sec")
            print(f"   - Minimum Wait Time: {metrics.get('minimum_wait_time_seconds', 0):.2f} sec")
            print(f"   - Total Customers Served: {metrics.get('total_customers_served', 0)}")

    print("=" * 60)


if __name__ == "__main__":
    main()
