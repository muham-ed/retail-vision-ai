import os
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # App Information
    APP_NAME: str = "StoreNightAnalytics"
    WORKER_ID: str = Field(
        default_factory=lambda: f"worker_{os.getenv('HOSTNAME', 'local')}_{os.getpid()}"
    )

    # Database Configuration (PostgreSQL read from env variables)
    POSTGRES_HOST: str = Field(
        default_factory=lambda: os.getenv("POSTGRES_HOST", "127.0.0.1")
    )
    POSTGRES_PORT: int = Field(
        default_factory=lambda: int(os.getenv("POSTGRES_PORT", "5433"))
    )
    POSTGRES_DB: str = Field(
        default_factory=lambda: os.getenv("POSTGRES_DB", "store_analytics")
    )
    POSTGRES_USER: str = Field(
        default_factory=lambda: os.getenv("POSTGRES_USER", "postgres")
    )
    # SECURITY: no "postgres" fallback. Empty default forces explicit config.
    POSTGRES_PASSWORD: str = Field(
        default_factory=lambda: os.getenv("POSTGRES_PASSWORD", "")
    )

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # RF-DETR Model Settings
    RFDETR_MODEL_VARIANT: str = "RFDETRLarge"
    RF_DETR_WEIGHTS_PATH: str = "weights/rfdetr_large.pt"
    RFDETR_CONFIDENCE_THRESHOLD: float = 0.35
    RFDETR_IOU_THRESHOLD: float = 0.50
    DEVICE: str = "cuda"

    # Target Class ID (1 for Person in RF-DETR)
    PERSON_CLASS_ID: int = 1

    # Video Processing Configuration
    FRAME_SKIP: int = 1
    LINE_CROSSING_MIN_FRAMES: int = 5
    HEATMAPS_DIR: str = "outputs/heatmaps"
    LOGS_DIR: str = "logs"

    # Distributed Worker & Resilience Configuration
    POLL_INTERVAL_SECONDS: float = 5.0
    HEARTBEAT_INTERVAL_SECONDS: float = 30.0
    REAPER_INTERVAL_SECONDS: float = 60.0
    TASK_TIMEOUT_SECONDS: float = 300.0
    MAX_ATTEMPTS: int = 3

    # RTSP reader tuning
    RTSP_BUFFER_SIZE: int = 2
    RTSP_MAX_RECONNECT_DELAY_SEC: float = 60.0

    # Track bridge tuning (NOT ReID; see core/track_bridge.py docstring)
    TRACK_BRIDGE_MAX_GAP_SEC: float = 2.5
    TRACK_BRIDGE_MAX_DISTANCE_PX: float = 150.0
    TRACK_BRIDGE_MAX_ANGLE_DEG: float = 45.0

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()

# Fail-fast: refuse to start without an explicit password
if not settings.POSTGRES_PASSWORD:
    raise RuntimeError(
        "POSTGRES_PASSWORD is not set. Create a .env file or export it as an "
        "environment variable. The old 'postgres' default is no longer accepted."
    )
