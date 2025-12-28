"""
Application configuration.
"""

from typing import List
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)
    
    APP_NAME: str = "market-data-service"
    DEBUG: bool = False
    
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/market_db"
    
    REDIS_URL: str = "redis://localhost:6379"
    
    JWT_SECRET_KEY: str = "your-secret-key"
    
    # Alpha Vantage API Key for real-time data
    ALPHA_VANTAGE_API_KEY: str = "7H5SWKSJMWEPJNGF"
    
    # Cache TTL in seconds
    CACHE_TTL_QUOTE: int = 60  # 1 minute for real-time quotes
    CACHE_TTL_DAILY: int = 3600  # 1 hour for daily data
    CACHE_TTL_FUNDAMENTALS: int = 86400  # 24 hours for fundamentals


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
