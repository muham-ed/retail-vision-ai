"""
Production RTSP reader with:
- Separate reader thread per stream
- Frame dropping via Queue(maxsize=N)
- Exponential backoff reconnect
- Health metrics
"""
import logging
import threading
import time
from dataclasses import dataclass
from queue import Queue, Empty, Full
from typing import Optional

import cv2
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class StreamHealth:
    stream_url: str
    connected: bool = False
    last_frame_at: float = 0.0
    frames_received: int = 0
    frames_dropped: int = 0
    reconnect_attempts: int = 0
    last_error: str = ""


class ThreadedRTSPReader:
    """
    Non-blocking RTSP reader. Never blocks the consumer.
    If the consumer is slow, old frames are dropped.
    """

    def __init__(self, stream_url: str, buffer_size: int = 2,
                 max_reconnect_delay_sec: float = 60.0):
        self.stream_url = stream_url
        self.buffer: Queue = Queue(maxsize=buffer_size)
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self.health = StreamHealth(stream_url=stream_url)
        self._max_backoff = max_reconnect_delay_sec
        self._lock = threading.Lock()

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(
            target=self._reader_loop,
            name=f"RTSP-{self.stream_url[:30]}",
            daemon=True
        )
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=5.0)

    def read(self, timeout: float = 1.0) -> Optional[np.ndarray]:
        """Get the most recent frame (blocking up to timeout). Returns None on timeout."""
        try:
            return self.buffer.get(timeout=timeout)
        except Empty:
            return None

    def _reader_loop(self) -> None:
        backoff = 1.0
        while not self._stop.is_set():
            cap = cv2.VideoCapture(self.stream_url, cv2.CAP_FFMPEG)
            if not cap.isOpened():
                with self._lock:
                    self.health.connected = False
                    self.health.reconnect_attempts += 1
                    self.health.last_error = "open_failed"
                logger.warning(f"[{self.stream_url}] open failed, retry in {backoff:.1f}s")
                self._stop.wait(backoff)
                backoff = min(backoff * 2.0, self._max_backoff)
                continue

            logger.info(f"[{self.stream_url}] connected")
            with self._lock:
                self.health.connected = True
                self.health.last_error = ""
            backoff = 1.0

            try:
                while not self._stop.is_set():
                    ok, frame = cap.read()
                    if not ok or frame is None:
                        with self._lock:
                            self.health.last_error = "read_failed"
                        break
                    with self._lock:
                        self.health.frames_received += 1
                        self.health.last_frame_at = time.time()
                    if self.buffer.full():
                        try:
                            self.buffer.get_nowait()
                            with self._lock:
                                self.health.frames_dropped += 1
                        except Empty:
                            pass
                    try:
                        self.buffer.put_nowait(frame)
                    except Full:
                        with self._lock:
                            self.health.frames_dropped += 1
            finally:
                cap.release()
                with self._lock:
                    self.health.connected = False

    def get_health(self) -> StreamHealth:
        with self._lock:
            return StreamHealth(
                stream_url=self.health.stream_url,
                connected=self.health.connected,
                last_frame_at=self.health.last_frame_at,
                frames_received=self.health.frames_received,
                frames_dropped=self.health.frames_dropped,
                reconnect_attempts=self.health.reconnect_attempts,
                last_error=self.health.last_error,
            )
