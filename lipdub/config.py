"""Settings, read from the environment or a local .env file."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    sarvam_api_key: str
    lipsync: bool
    data_dir: Path
    weights_dir: Path
    max_seconds: float


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        sarvam_api_key=os.getenv("SARVAM_API_KEY", "").strip(),
        lipsync=os.getenv("LIPSYNC", "on").strip().lower() not in ("off", "0", "false", "no"),
        data_dir=Path(os.getenv("DATA_DIR", "data")).resolve(),
        weights_dir=Path(os.getenv("WEIGHTS_DIR", "weights")).resolve(),
        max_seconds=float(os.getenv("MAX_SECONDS", "60")),
    )
