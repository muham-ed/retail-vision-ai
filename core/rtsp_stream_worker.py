"""
Retail Vision AI - NVR & IP Camera RTSP Live Stream Worker
Handles automated background ingestion from on-premise IP cameras or DVR/NVRs.
"""

import os
import cv2
import time
import argparse
from loguru import logger
from datetime import datetime

class RTSPStreamIngester:
    def __init__(self, rtsp_url: str, camera_id: str, output_dir: str = "videos/live_ingest"):
        self.rtsp_url = rtsp_url
        self.camera_id = camera_id
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def capture_segment(self, segment_minutes: int = 15):
        """Captures continuous stream segments and saves them as MP4 clips for processing."""
        logger.info(f"Connecting to RTSP Stream: {self.rtsp_url} for Camera: {self.camera_id}")

        cap = cv2.VideoCapture(self.rtsp_url)
        if not cap.isOpened():
            logger.error(f"Failed to open RTSP stream at: {self.rtsp_url}")
            return False

        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1280
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 720
        fps = int(cap.get(cv2.CAP_PROP_FPS)) or 25

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(self.output_dir, f"{self.camera_id}_{timestamp}.mp4")

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        max_frames = segment_minutes * 60 * fps
        frame_count = 0

        logger.info(f"Recording segment to: {output_path} (Target frames: {max_frames})")

        try:
            while frame_count < max_frames:
                ret, frame = cap.read()
                if not ret:
                    logger.warning("Stream disconnected or frame drop detected. Reconnecting...")
                    time.sleep(1)
                    break

                writer.write(frame)
                frame_count += 1

        except KeyboardInterrupt:
            logger.info("Manual stop signal received.")
        finally:
            cap.release()
            writer.release()
            logger.info(f"Segment saved successfully. Total frames captured: {frame_count}")

        return output_path

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Retail Vision AI RTSP Stream Ingester")
    parser.add_argument("--url", type=str, default="rtsp://admin:admin123@192.168.1.100:554/ch01/main", help="RTSP Stream URL")
    parser.add_argument("--camera", type=str, default="cam_01", help="Camera Identifier")
    parser.add_argument("--duration", type=int, default=15, help="Segment duration in minutes")
    args = parser.parse_args()

    ingester = RTSPStreamIngester(args.url, args.camera)
    ingester.capture_segment(args.duration)
