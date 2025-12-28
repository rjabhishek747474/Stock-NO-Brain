"""
Market Data Service - Main Application Entry Point
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.core.config import settings
from app.core.database import engine, Base
from app.api import stocks, fundamentals, search, earnings, sectors, indices, websocket, india

logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    logger.info(f"Starting {settings.APP_NAME}...")
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info(f"{settings.APP_NAME} started successfully")
    
    yield
    
    logger.info(f"Shutting down {settings.APP_NAME}...")
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description="""
## Market Data Service API

Real-time and historical market data for stocks, indices, and sectors.

### Features
- **Real-time Quotes**: Get live stock prices via REST or WebSocket
- **Historical Data**: OHLCV price history for charting
- **Fundamentals**: P/E ratios, earnings, financial metrics
- **Sector Analysis**: Track sector performance and heatmaps
- **Market Indices**: S&P 500, NASDAQ, Dow Jones tracking
- **Earnings Calendar**: Upcoming and past earnings events

### WebSocket Streaming
Connect to `/ws/quotes/{symbols}` for real-time price updates.
Example: `ws://localhost:8003/ws/quotes/AAPL,MSFT,GOOGL`
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": {"code": "INTERNAL_ERROR", "message": str(exc)}},
    )


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "service": settings.APP_NAME}


@app.get("/", tags=["Root"])
async def root():
    return {
        "service": settings.APP_NAME,
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "stocks": "/api/market/stocks/{symbol}",
            "quotes": "/api/market/stocks/{symbol}/quote",
            "prices": "/api/market/stocks/{symbol}/prices",
            "fundamentals": "/api/market/stocks/{symbol}/fundamentals",
            "sectors": "/api/market/sectors",
            "indices": "/api/market/indices",
            "earnings": "/api/market/earnings/calendar",
            "websocket": "/ws/quotes/{symbols}",
            "india": {
                "indices": "/api/market/india/indices",
                "nifty50": "/api/market/india/nifty50",
                "sectors": "/api/market/india/sectors",
                "status": "/api/market/india/status",
                "news": "/api/market/india/news",
            },
        },
    }


# Include REST routers
app.include_router(stocks.router, prefix="/api/market", tags=["Stocks"])
app.include_router(fundamentals.router, prefix="/api/market", tags=["Fundamentals"])
app.include_router(search.router, prefix="/api/market", tags=["Search"])
app.include_router(earnings.router, prefix="/api/market", tags=["Earnings"])
app.include_router(sectors.router, prefix="/api/market", tags=["Sectors"])
app.include_router(indices.router, prefix="/api/market", tags=["Market"])
app.include_router(india.router, prefix="/api/market", tags=["India"])

# Include WebSocket router
app.include_router(websocket.router, tags=["WebSocket"])


