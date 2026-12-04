import numpy as np
import supervision as sv
from typing import Dict, Any
from scenarios.base_scenario import BaseScenario
from scenarios.registry import ScenarioRegistry


@ScenarioRegistry.register
class QueueWaitTimeScenario(BaseScenario):
    """
    Scenario 5: Queue Wait Time Analysis (زمن انتظار الكاشير)
    Tracks individual customer entry/exit timestamps in cashier queue zones.
    """

    @property
    def scenario_name(self) -> str:
        return "queue_wait_time"

    def initialize(
        self, camera_config: Dict[str, Any], fps: float, width: int, height: int
    ) -> None:
        self.queue_zones = {}
        self.entry_times = {}
        self.completed_wait_times = {}

        configured_queues = camera_config.get(
            "queue_zones",
            [
                {
                    "name": "Cashier_Queue_1",
                    "polygon": [
                        [int(width * 0.6), int(height * 0.5)],
                        [int(width * 0.9), int(height * 0.5)],
                        [int(width * 0.9), int(height * 0.9)],
                        [int(width * 0.6), int(height * 0.9)],
                    ],
                }
            ],
        )

        for q in configured_queues:
            poly_np = np.array(q["polygon"], dtype=np.int32)
            q_name = q["name"]
            self.queue_zones[q_name] = sv.PolygonZone(polygon=poly_np)
            self.entry_times[q_name] = {}
            self.completed_wait_times[q_name] = []

    def process_frame(
        self,
        frame: np.ndarray,
        frame_idx: int,
        timestamp_sec: float,
        detections: sv.Detections,
    ) -> None:
        if detections.tracker_id is None or len(detections) == 0:
            return

        for q_name, zone in self.queue_zones.items():
            inside_mask = zone.trigger(detections=detections)
            inside_ids = set(detections.tracker_id[inside_mask])

            current_entries = self.entry_times[q_name]

            for tid in inside_ids:
                if tid not in current_entries:
                    current_entries[tid] = timestamp_sec

            exited_ids = set(current_entries.keys()) - inside_ids
            for tid in exited_ids:
                duration = timestamp_sec - current_entries[tid]
                if duration >= 1.0:
                    self.completed_wait_times[q_name].append(duration)
                del current_entries[tid]

    def get_final_results(self) -> Dict[str, Any]:
        results = {}
        for q_name, times in self.completed_wait_times.items():
            if not times:
                continue
            avg_wait = round(float(np.mean(times)), 2)
            max_wait = round(float(np.max(times)), 2)
            min_wait = round(float(np.min(times)), 2)

            results[q_name] = {
                "average_wait_time_seconds": avg_wait,
                "maximum_wait_time_seconds": max_wait,
                "minimum_wait_time_seconds": min_wait,
                "total_customers_served": len(times),
            }
        return results
