import os
import sys
import numpy as np
import pytest
import supervision as sv

# Make project importable when running `pytest` from repo root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def empty_detections():
    return sv.Detections.empty()


@pytest.fixture
def single_person():
    """One person at (500, 600) with bbox 100x200."""
    xyxy = np.array([[450, 400, 550, 600]], dtype=np.float32)
    confidence = np.array([0.9], dtype=np.float32)
    class_id = np.array([1], dtype=np.int32)
    tracker_id = np.array([42], dtype=np.int32)
    return sv.Detections(xyxy=xyxy, confidence=confidence,
                         class_id=class_id, tracker_id=tracker_id)


@pytest.fixture
def two_people():
    xyxy = np.array([
        [450, 400, 550, 600],
        [750, 400, 850, 600],
    ], dtype=np.float32)
    return sv.Detections(
        xyxy=xyxy,
        confidence=np.array([0.9, 0.85], dtype=np.float32),
        class_id=np.array([1, 1], dtype=np.int32),
        tracker_id=np.array([42, 43], dtype=np.int32),
    )
