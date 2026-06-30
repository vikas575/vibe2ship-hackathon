"""FastAPI application entry point — The Last-Minute Life Saver backend."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db, async_session
from app.api.v1.tasks import router as tasks_router
from app.jobs.cron import start_scheduler, stop_scheduler
from app.services.orchestrator import run_full_pipeline

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle: startup and shutdown."""
    # Startup
    logger.info("🚀 Starting The Last-Minute Life Saver backend...")
    await init_db()
    logger.info("✅ Database initialized")

    # Run initial pipeline to seed data for demo
    async with async_session() as db:
        summary = await run_full_pipeline(db)
        logger.info(f"✅ Initial pipeline seeded: {summary}")

    start_scheduler()
    logger.info("✅ Background scheduler started")

    yield

    # Shutdown
    stop_scheduler()
    logger.info("👋 Backend shut down gracefully")


app = FastAPI(
    title="The Last-Minute Life Saver",
    description="AI-powered productivity assistant that auto-schedules tasks and pre-executes the first 20% of your work.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow the Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tasks_router)


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "The Last-Minute Life Saver",
        "version": "1.0.0",
        "llm_provider": settings.LLM_PROVIDER,
    }
