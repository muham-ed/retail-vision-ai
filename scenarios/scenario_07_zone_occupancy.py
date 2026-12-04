import numpy as np
import supervision as sv
from typing import Dict, Any
from scenarios.base_scenario import BaseScenario
from scenarios.registry import ScenarioRegistry


@ScenarioRegistry.register
class ZoneOccupancyScenario(BaseScenario):
    """
    Scenario 7: Zone Occupancy Rate.

    Uses online stats (O(1) memory) instead of a per-frame list.
    """

    @property
    def scenario_name(self) -> str:
        return "zone_occupancy"

    def initialize(self, camera_config: Dict[str, Any], fps: float,
                   width: int, height: int) -> None:
        self.fps = fps
        self.occupancy_zones = {}
        self._stats = {}  # {zone: {sum, count, max, active_count}}

        configured_zones = camera_config.get("occupancy_zones", [
            {"name": "Aisle_1", "polygon": [
                [10, 10], [int(width * 0.4), 10],
                [int(width * 0.4), int(height * 0.8)],
                [10, int(height * 0.8)]]},
            {"name": "Aisle_2", "polygon": [
                [int(width * 0.45), 10], [int(width * 0.85), 10],
                [int(width * 0.85), int(height * 0.8)],
                [int(width * 0.45), int(height * 0.8)]]},
        ])

        for z in configured_zones:
            poly_np = np.array(z["polygon"], dtype=np.int32)
            self.occupancy_zones[z["name"]] = sv.PolygonZone(polygon=poly_np)
            self._stats[z["name"]] = {"sum": 0, "count": 0, "max": 0,
                                      "active": 0}

    def process_frame(self, frame: np.ndarray, frame_idx: int,
                      timestamp_sec: float, detections: sv.Detections) -> None:
        for z_name, zone in self.occupancy_zones.items():
            if len(detections) > 0:
                is_inside = zone.trigger(detections=detections)
                count = int(np.sum(is_inside))
            else:
                count = 0

            s = self._stats[z_name]
            s["sum"] += count
            s["count"] += 1
            s["active"] += 1 if count > 0 else 0
            if count > s["max"]:
                s["max"] = count

    def get_final_results(self) -> Dict[str, Any]:
        results = {}
        for z_name, s in self._stats.items():
            if s["count"] == 0:
                continue
            results[z_name] = {
                "average_occupancy": round(s["sum"] / s["count"], 2),
                "peak_occupancy": int(s["max"]),
                "active_time_percentage": round(
                    (s["active"] / s["count"]) * 100, 2),
                "total_samples": s["count"],
            }
        return results

