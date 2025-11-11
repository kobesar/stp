from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""

    # Application
    APP_NAME: str = "NFL Props Recommender"
    VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "postgresql://nflprops:nflprops123@db:5432/nflprops"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"
    CACHE_TTL: int = 900  # 15 minutes in seconds

    # API Keys
    ODDS_API_KEY: Optional[str] = None
    ESPN_API_KEY: Optional[str] = None

    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]

    # Scheduler
    DATA_UPDATE_INTERVAL_HOURS: int = 6

    # Model
    MODEL_VERSION: str = "1.0"
    MIN_CONFIDENCE_SCORE: float = 0.6
    MIN_EDGE_PERCENTAGE: float = 5.0

    # Feature Engineering
    ROLLING_WINDOWS: list = [3, 5, 10]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
