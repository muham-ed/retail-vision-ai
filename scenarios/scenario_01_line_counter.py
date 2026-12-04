import numpy as np
import supervision as sv
from typing import Dict, Any, List, Tuple
from scenarios.base_scenario import BaseScenario
from scenarios.registry import ScenarioRegistry


@ScenarioRegistry.register
class LineCounterScenario(BaseScenario):
    """
    Scenario 1: In/Out Line Counter with REAL hourly aggregation.

    Every crossing is recorded with its actual timestamp; hourly buckets
    are computed from real crossings, not from a synthetic distribution.
    Backward-compatible: still returns total_in / total_out / net_flow.
    """

    @property
    def scenario_name(self) -> str:
        return "line_counter"

    def initialize(
        self, camera_config: Dict[str, Any], fps: float, width: int, height: int
    ) -> None:
        self.fps = fps
        self._last_in = 0
        self._last_out = 0
        self._crossing_events: List[Tuple[float, str]] = []

        line_cfg = camera_config.get(
            "entry_line",
            {
                "start": [int(width * 0.1), int(height * 0.5)],
                "end": [int(width * 0.9), int(height * 0.5)],
            },
        )
        start_pt = sv.Point(x=line_cfg["start"][0], y=line_cfg["start"][1])
        end_pt = sv.Point(x=line_cfg["end"][0], y=line_cfg["end"][1])

        self.line_zone = sv.LineZone(
            start=start_pt,
            end=end_pt,
            triggering_anchors=(sv.Position.BOTTOM_CENTER,),
        )

    def process_frame(
        self,
        frame: np.ndarray,
        frame_idx: int,
        timestamp_sec: float,
        detections: sv.Detections,
    ) -> None:
        if len(detections) == 0:
            return

        self.line_zone.trigger(detections=detections)

        new_in = int(self.line_zone.in_count) - self._last_in
        new_out = int(self.line_zone.out_count) - self._last_out

        for _ in range(max(0, new_in)):
            self._crossing_events.append((float(timestamp_sec), "in"))
        for _ in range(max(0, new_out)):
            self._crossing_events.append((float(timestamp_sec), "out"))

        self._last_in = int(self.line_zone.in_count)
        self._last_out = int(self.line_zone.out_count)

    def get_final_results(self) -> Dict[str, Any]:
        total_in = int(self.line_zone.in_count)
        total_out = int(self.line_zone.out_count)

        hourly_in: Dict[int, int] = {}
        hourly_out: Dict[int, int] = {}
        for ts, direction in self._crossing_events:
            hour = int(ts // 3600)
            if direction == "in":
                hourly_in[hour] = hourly_in.get(hour, 0) + 1
            else:
                hourly_out[hour] = hourly_out.get(hour, 0) + 1

        all_hours = sorted(set(hourly_in) | set(hourly_out))
        hourly_traffic = [
            {
                "hour_offset": h,
                "in": int(hourly_in.get(h, 0)),
                "out": int(hourly_out.get(h, 0)),
            }
            for h in all_hours
        ]

        return {
            "total_in": total_in,
            "total_out": total_out,
            "net_flow": total_in - total_out,
            "crossing_events_count": len(self._crossing_events),
            "hourly_traffic": hourly_traffic,
        }
