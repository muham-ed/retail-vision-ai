import numpy as np
import pytest

from core.homography import Homography


def test_homography_requires_4_points():
    assert Homography.from_points([]) is None
    assert Homography.from_points([((0, 0), (0, 0))] * 3) is None


def test_homography_identity():
    pts = [
        ((0, 0), (0.0, 0.0)),
        ((100, 0), (1.0, 0.0)),
        ((100, 100), (1.0, 1.0)),
        ((0, 100), (0.0, 1.0)),
    ]
    h = Homography.from_points(pts)
    assert h is not None
    x, y = h.pixel_to_world(50, 50)
    assert pytest.approx(x, abs=0.05) == 0.5
    assert pytest.approx(y, abs=0.05) == 0.5


def test_homography_distance():
    pts = [
        ((0, 0), (0.0, 0.0)),
        ((100, 0), (1.0, 0.0)),
        ((100, 100), (1.0, 1.0)),
        ((0, 100), (0.0, 1.0)),
    ]
    h = Homography.from_points(pts)
    p1 = h.pixel_to_world(0, 0)
    p2 = h.pixel_to_world(100, 0)
    assert pytest.approx(h.world_distance_m(p1, p2), abs=0.05) == 1.0


def test_homography_from_empty_camera_config():
    assert Homography.load_from_camera_config({}) is None
    assert Homography.load_from_camera_config({"homography_calibration": []}) is None
