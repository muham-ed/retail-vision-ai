import numpy as np
import supervision as sv
from typing import Dict, Any
from scenarios.base_scenario import BaseScenario
from scenarios.registry import ScenarioRegistry


@ScenarioRegistry.register
class EmployeeAbsenceScenario(BaseScenario):
    """
    Scenario 6: Zone Vacancy (كان: Employee Absence).

    Bug fix: `employee_threshold_sec` was defined but never used.
    Now a person counts as "employee present" only after dwelling
    >= threshold in the zone. Absence is counted only after at least one
    employee has been confirmed — otherwise we don't know what "absent" means.
    """

    @property
    def scenario_name(self) -> str:
        return "employee_absence"  # keep scenario_name for backward compat

    def initialize(self, camera_config: Dict[str, Any], fps: float,
                   width: int, height: int) -> None:
        self.fps = fps
        self.employee_threshold_sec = 60.0
        self.employee_zones = {}
        self.zone_state = {}

        configured_zones = camera_config.get("employee_zones", [{
            "name": "Cashier_Desk_Staff",
            "polygon": [
                [int(width * 0.8), int(height * 0.1)],
                [int(width * 0.98), int(height * 0.1)],
                [int(width * 0.98), int(height * 0.4)],
                [int(width * 0.8), int(height * 0.4)],
            ],
        }])

        for z in configured_zones:
            poly_np = np.array(z["polygon"], dtype=np.int32)
            self.employee_zones[z["name"]] = sv.PolygonZone(
                polygon=poly_np,
                triggering_anchors=(sv.Position.BOTTOM_CENTER,),
            )
            self.zone_state[z["name"]] = {
                "people_first_seen": {},  # tid -> timestamp
                "employee_confirmed": False,
                "current_empty_start": None,
                "empty_spans": [],
                "last_timestamp": 0.0,
            }

    def process_frame(self, frame: np.ndarray, frame_idx: int,
                      timestamp_sec: float, detections: sv.Detections) -> None:
        for z_name, zone in self.employee_zones.items():
            state = self.zone_state[z_name]
            state["last_timestamp"] = timestamp_sec

            inside_ids = set()
            if len(detections) > 0 and detections.tracker_id is not None:
                inside_mask = zone.trigger(detections=detections)
                inside_ids = set(detections.tracker_id[inside_mask].tolist())

            # Update dwell timer per person
            for tid in inside_ids:
                if tid not in state["people_first_seen"]:
                    state["people_first_seen"][tid] = timestamp_sec
                dwell = timestamp_sec - state["people_first_seen"][tid]
                if dwell >= self.employee_threshold_sec:
                    state["employee_confirmed"] = True

            # Cleanup: forget people who left
            for tid in list(state["people_first_seen"].keys()):
                if tid not in inside_ids:
                    del state["people_first_seen"][tid]

            # Has at least one confirmed employee present right now?
            has_employee = any(
                timestamp_sec - first_seen >= self.employee_threshold_sec
                for first_seen in state["people_first_seen"].values()
            )

            # Only track absence AFTER first employee ever confirmed
            if state["employee_confirmed"]:
                if not has_employee:
                    if state["current_empty_start"] is None:
                        state["current_empty_start"] = timestamp_sec
                else:
                    if state["current_empty_start"] is not None:
                        span = timestamp_sec - state["current_empty_start"]
                        if span > 5.0:
                            state["empty_spans"].append(round(span, 2))
                        state["current_empty_start"] = None

    def get_final_results(self) -> Dict[str, Any]:
        results = {}
        for z_name, state in self.zone_state.items():
            # Flush ongoing absence
            if state["current_empty_start"] is not None:
                final = state["last_timestamp"] - state["current_empty_start"]
                if final > 5.0:
                    state["empty_spans"].append(round(final, 2))

            results[z_name] = {
                "employee_confirmed_seen": state["employee_confirmed"],
                "total_absence_seconds": round(
                    sum(state["empty_spans"]), 2
                ),
                "absence_incidents_count": len(state["empty_spans"]),
                "longest_absence_seconds": max(
                    state["empty_spans"], default=0.0
                ),
            }
        return results

