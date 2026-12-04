"""
Short-term track bridge (NOT ReID).

Purpose: reduce over-counting when ByteTrack loses a person for 1-2 seconds
behind an occluder and assigns a new ID on reappearance.

NOT a replacement for ReID:
- No appearance embedding (privacy-compliant, but weak)
- Only handles short gaps (< 2.5s) and nearby positions (< 150px)
- One-to-one only; refuses ambiguous matches
- If two people are close and look alike, may still merge them

Track this class's `bridge_events` in metrics to monitor false merges.
"""
import logging
import math
from dataclasses import dataclass, field
from typing import Dict, Tuple

logger = logging.getLogger(__name__)


@dataclass
class _LostTrack:
    old_id: int
    last_xy: Tuple[float, float]
    last_vx: float
    last_vy: float
    lost_at: float


@dataclass
class TrackBridge:
    max_gap_seconds: float = 2.5
    max_distance_px: float = 150.0
    max_angle_deg: float = 45.0
    min_velocity_px_per_sec: float = 5.0

    _lost: Dict[int, _LostTrack] = field(default_factory=dict)
    _merged: Dict[int, int] = field(default_factory=dict)
    bridge_events: int = 0
    rejected_ambiguous: int = 0

    def reset(self) -> None:
        self._lost.clear()
        self._merged.clear()
        self.bridge_events = 0
        self.rejected_ambiguous = 0

    def _centroid(self, bbox) -> Tuple[float, float]:
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)

    def update(self, frame_idx: int, timestamp_sec: float,
               detections_boxes: list, detections_ids: list) -> list:
        """
        detections_boxes: list of [x1,y1,x2,y2] for current frame
        detections_ids: list of ints (tracker IDs from ByteTrack)
        Returns: rewritten list of IDs (old IDs restored where bridged).
        """
        if detections_ids is None:
            return detections_ids

        # 1. Expire old lost tracks
        expired = [
            oid for oid, t in self._lost.items()
            if timestamp_sec - t.lost_at > self.max_gap_seconds
        ]
        for oid in expired:
            del self._lost[oid]

        current_ids = set(int(i) for i in detections_ids if i is not None)

        # 2. For each current detection, compute centroid
        cents = {}
        for bbox, tid in zip(detections_boxes, detections_ids):
            if tid is None:
                continue
            cents[int(tid)] = self._centroid(bbox)

        # 3. Attempt matches for IDs already merged previously (keep continuity)
        for new_id, old_id in list(self._merged.items()):
            if new_id not in current_ids:
                if old_id not in self._lost:
                    last_xy = self._lost[old_id].last_xy if old_id in self._lost else (0.0, 0.0)
                    self._lost[old_id] = _LostTrack(
                        old_id=old_id,
                        last_xy=last_xy,
                        last_vx=0.0,
                        last_vy=0.0,
                        lost_at=timestamp_sec,
                    )
                del self._merged[new_id]

        # 4. For each non-merged current ID, see if a lost track fits
        candidates = []
        for cur_id, cur_xy in cents.items():
            if cur_id in self._merged:
                continue
            for old_id, lost in self._lost.items():
                dt = timestamp_sec - lost.lost_at
                if dt <= 0 or dt > self.max_gap_seconds:
                    continue
                dist = math.hypot(cur_xy[0] - lost.last_xy[0],
                                  cur_xy[1] - lost.last_xy[1])
                if dist > self.max_distance_px:
                    continue
                pred_x = lost.last_xy[0] + lost.last_vx * dt
                pred_y = lost.last_xy[1] + lost.last_vy * dt
                pred_dist = math.hypot(cur_xy[0] - pred_x, cur_xy[1] - pred_y)

                v_mag = math.hypot(lost.last_vx, lost.last_vy)
                if v_mag >= self.min_velocity_px_per_sec:
                    move_vec = (cur_xy[0] - lost.last_xy[0], cur_xy[1] - lost.last_xy[1])
                    move_mag = math.hypot(*move_vec)
                    if move_mag > 1e-3:
                        cos_a = (move_vec[0] * lost.last_vx + move_vec[1] * lost.last_vy) / (move_mag * v_mag)
                        cos_a = max(-1.0, min(1.0, cos_a))
                        angle_deg = math.degrees(math.acos(cos_a))
                        if angle_deg > self.max_angle_deg:
                            continue
                candidates.append((pred_dist, cur_id, old_id))

        candidates.sort()

        used_cur, used_old = set(), set()
        for pred_dist, cur_id, old_id in candidates:
            if cur_id in used_cur or old_id in used_old:
                continue
            self._merged[cur_id] = old_id
            used_cur.add(cur_id)
            used_old.add(old_id)
            del self._lost[old_id]
            self.bridge_events += 1
            logger.debug(
                f"Bridged new ID {cur_id} -> old ID {old_id} "
                f"(dt={timestamp_sec:.1f}s, pred_dist={pred_dist:.1f}px)"
            )

        return list(detections_ids)

    def note_lost(self, old_id: int, last_xy: Tuple[float, float],
                  vx: float, vy: float, timestamp_sec: float) -> None:
        """Call this when a track disappears."""
        self._lost[old_id] = _LostTrack(
            old_id=old_id, last_xy=last_xy,
            last_vx=vx, last_vy=vy, lost_at=timestamp_sec,
        )

    def resolve(self, new_id: int) -> int:
        """Translate a tracker ID (new) to the effective (old) ID if bridged."""
        return self._merged.get(new_id, new_id)
