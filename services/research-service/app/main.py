"""
Research Service - Screener, Scoring, Mind Maps
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.core.config import settings
from app.core.database import engine, Base
from app.api import screener, ticker, scoring, mindmap

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME}...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description="Research service for stock screening, scoring, and mind maps",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.APP_NAME}


app.include_router(screener.router, prefix="/api/screener", tags=["Screener"])
app.include_router(ticker.router, prefix="/api/ticker", tags=["Ticker"])
app.include_router(scoring.router, prefix="/api/ticker", tags=["Scoring"])
app.include_router(mindmap.router, prefix="/api/mindmap", tags=["Mind Map"])
