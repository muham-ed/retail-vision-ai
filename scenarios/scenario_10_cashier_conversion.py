import numpy as np
import supervision as sv
from typing import Dict, Any
from scenarios.base_scenario import BaseScenario
from scenarios.registry import ScenarioRegistry


@ScenarioRegistry.register
class CashierConversionScenario(BaseScenario):
    """
    Scenario 10: Cashier Arrival Rate (كان: Cashier Conversion).

    Honest naming: this measures whether entrance visitors later reach
    the cashier zone. It does NOT prove a purchase happened. Field names
    updated accordingly, with deprecated aliases kept for backward compat.
    """

    @property
    def scenario_name(self) -> str:
        return "cashier_conversion"  # scenario_name kept for backward compat

    def initialize(self, camera_config: Dict[str, Any], fps: float,
                   width: int, height: int) -> None:
        self.fps = fps
        entrance_poly = camera_config.get("entrance_zone", [
            [0, int(height * 0.6)], [int(width * 0.4), int(height * 0.6)],
            [int(width * 0.4), height], [0, height],
        ])
        cashier_poly = camera_config.get("cashier_zone", [
            [int(width * 0.6), int(height * 0.5)], [width, int(height * 0.5)],
            [width, height], [int(width * 0.6), height],
        ])

        self.entrance_zone = sv.PolygonZone(
            polygon=np.array(entrance_poly, dtype=np.int32))
        self.cashier_zone = sv.PolygonZone(
            polygon=np.array(cashier_poly, dtype=np.int32))

        self.entrance_visitors = set()
        self.cashier_visitors = set()

    def process_frame(self, frame: np.ndarray, frame_idx: int,
                      timestamp_sec: float, detections: sv.Detections) -> None:
        if detections.tracker_id is None or len(detections) == 0:
            return
        entrance_mask = self.entrance_zone.trigger(detections=detections)
        for tid in detections.tracker_id[entrance_mask]:
            self.entrance_visitors.add(int(tid))
        cashier_mask = self.cashier_zone.trigger(detections=detections)
        for tid in detections.tracker_id[cashier_mask]:
            self.cashier_visitors.add(int(tid))

    def get_final_results(self) -> Dict[str, Any]:
        total_entrance = len(self.entrance_visitors)
        reached_cashier = len(
            self.entrance_visitors & self.cashier_visitors
        )
        arrival_rate = (
            round(reached_cashier / total_entrance * 100.0, 2)
            if total_entrance > 0 else 0.0
        )
        return {
            "total_entrance_visitors": total_entrance,
            "total_cashier_visitors": len(self.cashier_visitors),
            # Honest fields:
            "reached_cashier_count": reached_cashier,
            "cashier_arrival_rate_percentage": arrival_rate,
            # Deprecated aliases (kept for backward compat with existing DB rows):
            "converted_buyers_count": reached_cashier,
            "cashier_conversion_rate_percentage": arrival_rate,
        }

