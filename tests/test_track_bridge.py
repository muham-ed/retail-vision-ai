from core.track_bridge import TrackBridge


def test_bridge_reset():
    b = TrackBridge()
    b.bridge_events = 5
    b.reset()
    assert b.bridge_events == 0
    assert b._merged == {}
    assert b._lost == {}


def test_bridge_no_match_too_far():
    b = TrackBridge(max_distance_px=50.0)
    b.note_lost(old_id=1, last_xy=(100, 100), vx=0, vy=0, timestamp_sec=1.0)
    b.update(2, 2.0, [[500, 500, 600, 600]], [99])
    assert 99 not in b._merged
    assert b.bridge_events == 0


def test_bridge_match_nearby():
    b = TrackBridge(max_distance_px=200.0, max_angle_deg=90.0)
    b.note_lost(old_id=1, last_xy=(100, 100), vx=0, vy=0, timestamp_sec=1.0)
    b.update(2, 1.5, [[140, 100, 160, 200]], [99])
    assert b._merged.get(99) == 1
    assert b.bridge_events == 1


def test_bridge_respects_max_gap():
    b = TrackBridge(max_gap_seconds=1.0)
    b.note_lost(old_id=1, last_xy=(100, 100), vx=0, vy=0, timestamp_sec=1.0)
    b.update(3, 3.0, [[100, 100, 150, 200]], [99])
    assert 99 not in b._merged


def test_bridge_expires_old_lost():
    b = TrackBridge(max_gap_seconds=1.0)
    b.note_lost(old_id=1, last_xy=(100, 100), vx=0, vy=0, timestamp_sec=1.0)
    b.update(2, 5.0, [], [])
    assert b._lost == {}


def test_resolve_passthrough():
    b = TrackBridge()
    assert b.resolve(42) == 42
