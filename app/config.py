from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache
import json


class Settings(BaseSettings):
    # Telegram Bot
    BOT_TOKEN: str
    ADMIN_IDS: List[int] = []

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://uzex_user:uzex_pass@localhost:5432/uzex_tender_db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # AI Classifier
    AI_PROVIDER: str = "openai"
    AI_API_KEY: Optional[str] = None
    AI_MODEL: str = "gpt-4o-mini"

    # Scraper settings
    SCRAPER_INTERVAL_MINUTES: int = 30
    SCRAPER_TIMEOUT_SECONDS: int = 30
    SCRAPER_MAX_RETRIES: int = 3
    SCRAPER_RETRY_BACKOFF: int = 2

    # Notification settings
    NOTIFICATION_RATE_LIMIT: int = 30
    NOTIFICATION_MAX_RETRIES: int = 3

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/bot.log"

    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @property
    def bot_token(self) -> str:
        return self.BOT_TOKEN

    @property
    def admin_ids(self) -> List[int]:
        return self.ADMIN_IDS

    @property
    def database_url(self) -> str:
        return self.DATABASE_URL

    @property
    def redis_url(self) -> str:
        return self.REDIS_URL

    @property
    def ai_provider(self) -> str:
        return self.AI_PROVIDER

    @property
    def ai_api_key(self) -> Optional[str]:
        return self.AI_API_KEY

    @property
    def ai_model(self) -> str:
        return self.AI_MODEL

    @property
    def scraper_interval_minutes(self) -> int:
        return self.SCRAPER_INTERVAL_MINUTES

    @property
    def scraper_timeout_seconds(self) -> int:
        return self.SCRAPER_TIMEOUT_SECONDS

    @property
    def scraper_max_retries(self) -> int:
        return self.SCRAPER_MAX_RETRIES

    @property
    def scraper_retry_backoff(self) -> int:
        return self.SCRAPER_RETRY_BACKOFF

    @property
    def notification_rate_limit(self) -> int:
        return self.NOTIFICATION_RATE_LIMIT

    @property
    def notification_max_retries(self) -> int:
        return self.NOTIFICATION_MAX_RETRIES

    @property
    def log_level(self) -> str:
        return self.LOG_LEVEL

    @property
    def log_file(self) -> str:
        return self.LOG_FILE

    @property
    def environment(self) -> str:
        return self.ENVIRONMENT

    @property
    def debug(self) -> bool:
        return self.DEBUG


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
