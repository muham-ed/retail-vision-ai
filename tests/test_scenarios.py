import numpy as np
import pytest
import supervision as sv

from scenarios.scenario_01_line_counter import LineCounterScenario
from scenarios.scenario_02_zone_dwell import ZoneDwellScenario
from scenarios.scenario_04_queue_length import QueueLengthScenario
from scenarios.scenario_05_queue_wait_time import QueueWaitTimeScenario
from scenarios.scenario_07_zone_occupancy import ZoneOccupancyScenario
from scenarios.scenario_08_shelf_stoppage import ShelfStoppageScenario
from scenarios.scenario_10_cashier_conversion import CashierConversionScenario


def _init(scn, w=1280, h=720, fps=25.0):
    scn.initialize({}, fps=fps, width=w, height=h)


def _feed(scn, det, frames=10, fps=25.0):
    for i in range(frames):
        scn.process_frame(np.zeros((720, 1280, 3), dtype=np.uint8),
                          frame_idx=i, timestamp_sec=i / fps, detections=det)


def test_line_counter_empty():
    s = LineCounterScenario()
    _init(s)
    _feed(s, sv.Detections.empty())
    r = s.get_final_results()
    assert r["total_in"] == 0
    assert r["total_out"] == 0
    assert r["hourly_traffic"] == []


def test_line_counter_hourly_matches_total(single_person):
    s = LineCounterScenario()
    _init(s)
    _feed(s, single_person, frames=100)
    r = s.get_final_results()
    hourly_in = sum(x["in"] for x in r["hourly_traffic"])
    assert hourly_in == r["total_in"], "Hourly sum must equal total_in"


def test_zone_dwell_empty():
    s = ZoneDwellScenario()
    _init(s)
    _feed(s, sv.Detections.empty())
    r = s.get_final_results()
    for zone, data in r.items():
        assert data["average_dwell_seconds"] == 0.0


def test_zone_dwell_single_person(single_person):
    s = ZoneDwellScenario()
    _init(s)
    _feed(s, single_person, frames=25)
    r = s.get_final_results()
    assert any(d["total_unique_visitors"] >= 1 for d in r.values())


def test_queue_length_empty():
    s = QueueLengthScenario()
    _init(s)
    _feed(s, sv.Detections.empty(), frames=30)
    r = s.get_final_results()
    for q, d in r.items():
        assert d["maximum_queue_length"] == 0
        assert d["average_queue_length"] == 0.0


def test_queue_wait_single_person(single_person):
    s = QueueWaitTimeScenario()
    _init(s)
    _feed(s, single_person, frames=50)
    r = s.get_final_results()
    total_served = sum(d["total_customers_served"] for d in r.values())
    assert total_served >= 0


def test_zone_occupancy_empty():
    s = ZoneOccupancyScenario()
    _init(s)
    _feed(s, sv.Detections.empty(), frames=30)
    r = s.get_final_results()
    for z, d in r.items():
        assert d["peak_occupancy"] == 0
        assert d["active_time_percentage"] == 0.0


def test_shelf_stoppage_empty():
    s = ShelfStoppageScenario()
    _init(s)
    _feed(s, sv.Detections.empty(), frames=30)
    r = s.get_final_results()
    for shelf, d in r.items():
        assert d["total_stoppages_count"] == 0


def test_cashier_conversion_empty():
    s = CashierConversionScenario()
    _init(s)
    _feed(s, sv.Detections.empty(), frames=10)
    r = s.get_final_results()
    assert r["total_entrance_visitors"] == 0
    assert r["cashier_arrival_rate_percentage"] == 0.0
    assert r["converted_buyers_count"] == 0


def test_cashier_conversion_aliases():
    s = CashierConversionScenario()
    _init(s)
    _feed(s, sv.Detections.empty(), frames=5)
    r = s.get_final_results()
    assert r["cashier_arrival_rate_percentage"] == r["cashier_conversion_rate_percentage"]
    assert r["reached_cashier_count"] == r["converted_buyers_count"]
