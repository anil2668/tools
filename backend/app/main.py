"""FastAPI main application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import (
    auth,
    governance,
    risk,
    compliance,
    assets,
    audit,
    ai,
    dashboard,
    health,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for FastAPI application."""
    # Startup
    logger.info("Starting GRC Platform API...")
    init_db()
    logger.info("Database initialized successfully")
    yield
    # Shutdown
    logger.info("Shutting down GRC Platform API...")


# Create FastAPI application
app = FastAPI(
    title=settings.API_TITLE,
    description="Integrated Governance, Risk & Compliance Platform with AI-Assisted Analysis",
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(governance.router, prefix="/api/governance", tags=["Governance"])
app.include_router(risk.router, prefix="/api/risks", tags=["Risk Management"])
app.include_router(compliance.router, prefix="/api/compliance", tags=["Compliance"])
app.include_router(assets.router, prefix="/api/assets", tags=["Asset Management"])
app.include_router(audit.router, prefix="/api/audits", tags=["Audit Management"])
app.include_router(ai.router, prefix="/api/ai", tags=["AI Services"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to GRC Platform API",
        "version": settings.API_VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_DEBUG,
    )
