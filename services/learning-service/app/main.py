"""
Learning Service - Main Application
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.core.config import settings
from app.core.database import engine, Base
from app.api import courses, lessons, quizzes, progress, content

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
    description="Learning and education service for stock market training",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.APP_NAME}


@app.get("/")
async def root():
    return {"service": settings.APP_NAME, "version": "1.0.0"}


app.include_router(courses.router, prefix="/api/learning", tags=["Courses"])
app.include_router(lessons.router, prefix="/api/learning", tags=["Lessons"])
app.include_router(quizzes.router, prefix="/api/learning", tags=["Quizzes"])
app.include_router(progress.router, prefix="/api/learning", tags=["Progress"])
app.include_router(content.router, prefix="/api/learning", tags=["Content"])
