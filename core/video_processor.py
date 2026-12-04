import cv2
import time
import gc
import logging
from typing import Dict, Any

from config.settings import settings
from database.db_manager import DatabaseManager
from core.detector import RFDetrDetector
from core.tracker import SupervisionTracker
from core.track_bridge import TrackBridge
from core.homography import Homography
from scenarios.registry import ScenarioRegistry

logger = logging.getLogger(__name__)


class VideoProcessor:
    def __init__(self, detector: RFDetrDetector, tracker: SupervisionTracker):
        self.detector = detector
        self.tracker = tracker
        self.track_bridge = TrackBridge()

    def process_video_task(self, task_id: str, camera_id: str, video_path: str) -> Dict[str, Any]:
        logger.info(f"Starting analysis for Task [{task_id}], Camera [{camera_id}], File [{video_path}]")

        if hasattr(self.tracker, "reset"):
            self.tracker.reset()
        self.track_bridge.reset()

        camera_config = DatabaseManager.get_camera_config(camera_id)
        homography = Homography.load_from_camera_config(camera_config)

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise FileNotFoundError(f"Cannot open video file: {video_path}")

        try:
            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            logger.info(f"Video specs: {width}x{height} @ {fps:.1f} FPS, Total Frames: {total_frames}")

            scenarios = ScenarioRegistry.get_all_scenarios()
            for scenario in scenarios:
                scenario.initialize(camera_config=camera_config, fps=fps, width=width, height=height)
                if hasattr(scenario, "task_id"):
                    scenario.task_id = task_id
                if hasattr(scenario, "camera_id"):
                    scenario.camera_id = camera_id

            frame_idx = 0
            start_time = time.time()
            frame_skip = max(1, settings.FRAME_SKIP)
            failed_scenarios: Dict[str, str] = {}
            prev_active_ids = set()
            prev_centroids = {}
            prev_vel = {}

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                frame_idx += 1
                if frame_idx % frame_skip != 0:
                    continue

                timestamp_sec = frame_idx / fps

                detections = self.detector.detect(frame)
                tracked_detections = self.tracker.update(detections)

                if tracked_detections.tracker_id is not None and len(tracked_detections) > 0:
                    current_ids = [int(t) for t in tracked_detections.tracker_id]
                    current_boxes = tracked_detections.xyxy.tolist()

                    current_set = set(current_ids)
                    for old_id in prev_active_ids - current_set:
                        if old_id in prev_centroids:
                            vx, vy = prev_vel.get(old_id, (0.0, 0.0))
                            self.track_bridge.note_lost(
                                old_id, prev_centroids[old_id], vx, vy, timestamp_sec
                            )

                    # Update track bridge & resolve IDs
                    self.track_bridge.update(
                        frame_idx=frame_idx,
                        timestamp_sec=timestamp_sec,
                        detections_boxes=current_boxes,
                        detections_ids=current_ids,
                    )
                    resolved_ids = np.array(
                        [self.track_bridge.resolve(tid) for tid in current_ids], dtype=np.int32
                    )
                    tracked_detections.tracker_id = resolved_ids

                    new_prev_centroids = {}
                    new_prev_vel = {}
                    for bbox, tid in zip(current_boxes, resolved_ids):
                        tid_int = int(tid)
                        cx = (bbox[0] + bbox[2]) / 2.0
                        cy = (bbox[1] + bbox[3]) / 2.0
                        new_prev_centroids[tid_int] = (cx, cy)
                        if tid_int in prev_centroids:
                            px, py = prev_centroids[tid_int]
                            dt = (1.0 / fps) * frame_skip
                            new_prev_vel[tid_int] = ((cx - px) / dt, (cy - py) / dt)
                        else:
                            new_prev_vel[tid_int] = (0.0, 0.0)

                    prev_centroids = new_prev_centroids
                    prev_vel = new_prev_vel
                    prev_active_ids = set(int(t) for t in resolved_ids)

                for scenario in scenarios:
                    try:
                        scenario.process_frame(
                            frame=frame,
                            frame_idx=frame_idx,
                            timestamp_sec=timestamp_sec,
                            detections=tracked_detections,
                        )
                    except Exception as sc_err:
                        failed_scenarios[scenario.scenario_name] = str(sc_err)
                        logger.error(
                            f"Scenario [{scenario.scenario_name}] failed at frame {frame_idx}: {sc_err}"
                        )

                if frame_idx % 300 == 0:
                    elapsed = time.time() - start_time
                    proc_fps = frame_idx / elapsed if elapsed > 0 else 0
                    logger.info(f"Task [{task_id}] progress: {frame_idx}/{total_frames} ({proc_fps:.1f} FPS)")

            all_results: Dict[str, Any] = {}
            for scenario in scenarios:
                if scenario.scenario_name in failed_scenarios:
                    continue
                try:
                    all_results[scenario.scenario_name] = scenario.get_final_results()
                except Exception as fin_err:
                    failed_scenarios[scenario.scenario_name] = f"get_final_results: {fin_err}"
                    logger.error(f"Scenario [{scenario.scenario_name}] failed at get_final_results: {fin_err}")

            all_results["track_bridge_diagnostics"] = {
                "bridge_events": self.track_bridge.bridge_events,
                "rejected_ambiguous": self.track_bridge.rejected_ambiguous,
                "homography_available": homography is not None,
            }

            DatabaseManager.save_all_scenario_results(
                task_id=task_id,
                camera_id=camera_id,
                results_dict=all_results,
            )

            total_elapsed = time.time() - start_time
            logger.info(
                f"Task [{task_id}] completed in {total_elapsed:.2f}s "
                f"({len(all_results)} scenarios OK, {len(failed_scenarios)} failed)."
            )

            if failed_scenarios:
                logger.warning(f"Failed scenarios for task [{task_id}]: {failed_scenarios}")

            return all_results

        finally:
            cap.release()
            try:
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass
            gc.collect()
