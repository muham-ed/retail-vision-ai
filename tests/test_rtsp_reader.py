import time
import pytest

from core.rtsp_stream_worker import ThreadedRTSPReader


@pytest.mark.timeout(15)
def test_rtsp_reader_starts_and_stops_cleanly():
    r = ThreadedRTSPReader("rtsp://invalid.local/nonexistent", max_reconnect_delay_sec=2.0)
    r.start()
    time.sleep(1.0)
    health = r.get_health()
    assert health.connected is False or health.reconnect_attempts > 0
    r.stop()


def test_rtsp_reader_read_timeout_returns_none():
    r = ThreadedRTSPReader("rtsp://invalid.local/x", max_reconnect_delay_sec=1.0)
    assert r.read(timeout=0.2) is None
