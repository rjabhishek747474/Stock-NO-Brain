from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "thesis-service"
    DEBUG: bool = False
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/thesis_db"
    REDIS_URL: str = "redis://localhost:6379"
    JWT_SECRET_KEY: str = "your-secret-key"
    MARKET_SERVICE_URL: str = "http://market-data-service:8000"
    RESEARCH_SERVICE_URL: str = "http://research-service:8000"

    class Config:
        env_file = ".env"


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
