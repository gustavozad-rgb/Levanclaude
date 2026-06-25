"""Application configuration."""
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    # Application
    app_name: str = "Real Estate Auction Scraper"
    app_env: str = "development"
    debug: bool = True
    log_level: str = "INFO"

    # Database
    database_url: str = "postgresql://user:password@localhost:5432/auction_scraper_db"
    sqlalchemy_echo: bool = False

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_cache_expiration: int = 300

    # Elasticsearch
    elasticsearch_url: str = "http://localhost:9200"
    elasticsearch_index_prefix: str = "auctions"

    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # API
    api_prefix: str = "/api/v1"
    api_title: str = "Real Estate Auction Scraper API"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Authentication
    secret_key: str = "your-super-secret-key-change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Scraper Settings
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    request_timeout: int = 30
    max_retries: int = 3
    concurrent_scrapers: int = 4

    # Notifications
    notification_email_from: Optional[str] = "noreply@example.com"
    smtp_host: Optional[str] = "localhost"
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None

    # Monitoring
    prometheus_enabled: bool = True
    sentry_dsn: Optional[str] = None

    class Config:
        """Pydantic config."""
        env_file = ".env"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
