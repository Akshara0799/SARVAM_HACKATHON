import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")


@dataclass
class Settings:
    sarvam_api_key: str = os.getenv("SARVAM_API_KEY", "").strip()
    sarvam_chat_model: str = os.getenv("SARVAM_CHAT_MODEL", "").strip() or "sarvam-105b"
    database_url: str = os.getenv("DATABASE_URL", "").strip() or f"sqlite:///{BACKEND_DIR / 'linguaverse.db'}"
    cors_origins: tuple[str, ...] = tuple(
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if origin.strip()
    )

    @property
    def live(self) -> bool:
        """Whether live Sarvam features (AI partner, custom lessons, speech) can run."""
        return bool(self.sarvam_api_key)


settings = Settings()
