"""
Perspective homography — pixel coordinates -> ground-plane meters.

CRITICAL LIMITATIONS (read before using):

1. You CANNOT compute homography from scratch. You need AT LEAST 4 points
   whose real-world (X, Y) coordinates are known. In practice you must
   physically place a calibration target on the store floor (e.g., a
   1m x 1m checkerboard) and read its 4 corners' pixel positions from
   ONE reference frame of the camera.

2. Person bbox bottom-center is an APPROXIMATION of foot position.
   - Works if all people are similar height and stand on the same floor
   - Fails on stairs, raised platforms, or in a busy checkout lane
   - Children will be measured ~30% closer than reality

3. "Area occupied by people" computed from bbox widths in world
   coordinates is WRONG. Bboxes are rectangles, not body silhouettes.
   Do not use this for density/occupancy calculations.

4. Without calibration -> pixel_to_world() returns None. Never make up
   numbers. Display "—" in the dashboard.
"""
import logging
import math
from typing import Optional, List, Tuple

import cv2
import numpy as np

logger = logging.getLogger(__name__)

# A calibration point maps a pixel location to a ground-plane point (meters).
CalibrationPoint = Tuple[Tuple[float, float], Tuple[float, float]]


class Homography:
    def __init__(self, matrix: np.ndarray):
        self.matrix = matrix
        self.inverse = np.linalg.inv(matrix)

    @classmethod
    def from_points(cls, points: List[CalibrationPoint]) -> Optional["Homography"]:
        if len(points) < 4:
            logger.warning("Homography requires at least 4 calibration points.")
            return None
        src = np.array([p[0] for p in points], dtype=np.float32)
        dst = np.array([p[1] for p in points], dtype=np.float32)
        matrix, _ = cv2.findHomography(src, dst, cv2.RANSAC)
        if matrix is None:
            logger.error("findHomography failed — check for collinear points.")
            return None
        return cls(matrix)

    def pixel_to_world(self, px: float, py: float) -> Optional[Tuple[float, float]]:
        pt = np.array([[[px, py]]], dtype=np.float32)
        try:
            out = cv2.perspectiveTransform(pt, self.matrix)
            return float(out[0][0][0]), float(out[0][0][1])
        except Exception as e:
            logger.error(f"pixel_to_world failed: {e}")
            return None

    def world_distance_m(self, p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

    @staticmethod
    def load_from_camera_config(camera_config: dict) -> Optional["Homography"]:
        """Loads a calibration from camera_config['homography_calibration']."""
        raw = camera_config.get("homography_calibration")
        if not raw:
            return None
        try:
            points = [
                ((float(p["pixel"][0]), float(p["pixel"][1])),
                 (float(p["world"][0]), float(p["world"][1])))
                for p in raw
            ]
            return Homography.from_points(points)
        except (KeyError, IndexError, ValueError) as e:
            logger.error(f"Invalid homography_calibration in camera config: {e}")
            return None
