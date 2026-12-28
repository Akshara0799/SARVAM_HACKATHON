import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


@dataclass
class Settings:
    sarvam_api_key: str = os.getenv("SARVAM_API_KEY", "").strip()
    sarvam_chat_model: str = os.getenv("SARVAM_CHAT_MODEL", "sarvam-105b")
    database_url: str = os.getenv("DATABASE_URL", f"sqlite:///{Path(__file__).resolve().parent.parent / 'skillsprint.db'}")
    cors_origins: tuple[str, ...] = tuple(
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if origin.strip()
    )
    dev_fallback: bool = os.getenv("DEV_FALLBACK", "true").lower() in {"1", "true", "yes"}


settings = Settings()
