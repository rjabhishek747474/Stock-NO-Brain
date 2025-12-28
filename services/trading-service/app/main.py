"""
Trading Service - Paper Trading and Trade Execution
"""

import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.core.config import settings
from app.core.database import engine, Base
from app.api import (
    simulator, orders, positions, trades, analytics, risk, journal, replay,
    leaderboard, api_keys, gamification, options, multi_asset, notifications
)
from app.services.order_executor import order_executor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME}...")
    
    # Create database tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Start order executor background task
    executor_task = asyncio.create_task(order_executor.start())
    logger.info("Order executor started")
    
    yield
    
    # Shutdown
    order_executor.stop()
    executor_task.cancel()
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description="Paper trading and trade execution service with advanced features",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.APP_NAME, "version": "2.0.0"}


# ============ Core Trading Routes ============
app.include_router(simulator.router, prefix="/api/simulator", tags=["Simulator"])
app.include_router(orders.router, prefix="/api/simulator", tags=["Orders"])
app.include_router(positions.router, prefix="/api/simulator", tags=["Positions"])
app.include_router(trades.router, prefix="/api/trade", tags=["Trades"])

# ============ Analytics & Risk ============
app.include_router(analytics.router, prefix="/api", tags=["Analytics"])
app.include_router(risk.router, prefix="/api", tags=["Risk"])

# ============ Journal & Replay ============
app.include_router(journal.router, prefix="/api", tags=["Journal"])
app.include_router(replay.router, prefix="/api", tags=["Replay"])

# ============ Social Features ============
app.include_router(leaderboard.router, prefix="/api", tags=["Leaderboard"])
app.include_router(gamification.router, prefix="/api", tags=["Gamification"])

# ============ Advanced Trading ============
app.include_router(options.router, prefix="/api", tags=["Options"])
app.include_router(multi_asset.router, prefix="/api", tags=["Multi-Asset"])

# ============ Infrastructure ============
app.include_router(api_keys.router, prefix="/api", tags=["API Keys"])
app.include_router(notifications.router, prefix="/api", tags=["Notifications"])

