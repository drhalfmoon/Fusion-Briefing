from functools import lru_cache
from pathlib import Path
from typing import Dict

from pydantic_settings import BaseSettings, SettingsConfigDict


ALLOWED_CATEGORIES = [
    "AI/ML & Surrogates",
    "MHD & Stability",
    "Transport & Turbulence",
    "Stellarator Optimization",
    "Disruptions & Runaway Electrons",
    "Exascale & Digital Twins",
    "Novel Theory & Methods",
]

DEFAULT_RSS_FEEDS: Dict[str, str] = {
    "Nuclear Fusion": "https://iopscience.iop.org/journal/rss/0029-5515",
    "Physics of Plasmas": "https://pubs.aip.org/rss/site_1000043/1000024.xml",
    "Journal of Plasma Physics": "https://www.cambridge.org/core/rss/product/id/8B36F46985F19263839C621412F66D5E",
    "Physical Review Letters": "https://feeds.aps.org/rss/tocsec/PRL-PlasmaPhysics.xml",
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    gemini_fast_model: str = "gemini-2.5-flash"

    database_url: str = "sqlite:///./data/fusion_pulse.db"

    cron_hour: int = 8
    cron_minute: int = 0
    weekly_cron_day: str = "sun"
    weekly_cron_hour: int = 20
    weekly_cron_minute: int = 0
    timezone: str = "UTC"

    lookback_hours: int = 48
    arxiv_max_results: int = 40
    mock_mode: bool = False

    # Optional HTTP Basic Auth (enabled whenever APP_PASSWORD is set)
    app_username: str = "admin"
    app_password: str = ""

    # Optional path to built frontend assets
    static_dir: str = str(Path(__file__).resolve().parents[2] / "frontend" / "dist")


@lru_cache
def get_settings() -> Settings:
    return Settings()
