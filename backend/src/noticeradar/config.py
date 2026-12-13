"""All runtime configuration comes from environment variables."""
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    timezone: str
    allowed_origin: str
    extractor: str
    data_dir: str


def load_settings() -> Settings:
    return Settings(
        timezone=os.getenv("APP_TIMEZONE", "Asia/Kolkata"),
        allowed_origin=os.getenv("ALLOWED_ORIGIN", "http://localhost:5173"),
        extractor=os.getenv("EXTRACTOR", "local"),
        data_dir=os.getenv("DATA_DIR", str(Path(__file__).resolve().parents[2] / ".data")),
    )
