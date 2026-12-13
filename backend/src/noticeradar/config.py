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
    region: str
    table: str
    bucket: str
    access_code: str
    model_id: str


def load_settings() -> Settings:
    return Settings(
        timezone=os.getenv("APP_TIMEZONE", "Asia/Kolkata"),
        allowed_origin=os.getenv("ALLOWED_ORIGIN", "http://localhost:5173"),
        extractor=os.getenv("EXTRACTOR", "local"),
        region=os.getenv("AWS_REGION", "ap-south-1"),
        model_id=os.getenv("BEDROCK_MODEL_ID", "global.amazon.nova-2-lite-v1:0"),
        table=os.getenv("TABLE_NAME", ""),
        bucket=os.getenv("BUCKET_NAME", ""),
        access_code=os.getenv("ACCESS_CODE", ""),
        data_dir=os.getenv("DATA_DIR", str(Path(__file__).resolve().parents[2] / ".data")),
    )
