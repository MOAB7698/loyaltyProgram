import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.core.config import settings
# Database tables are created via Alembic migrations
from app.core.logging import setup_logging
from app.api.v1.api import api_router
from app.core.celery_app import celery_app


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    setup_logging()
    # Database tables are created via Alembic migrations
    logging.info("Application startup complete")
    yield
    # Shutdown
    logging.info("Application shutdown")


app = FastAPI(
    title="Customer Loyalty Club API",
    version="1.0.0",
    description="SaaS platform for customer loyalty management",
    lifespan=lifespan,
)

# Set up middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS,
)

# Include routers
app.include_router(api_router, prefix="/api/v1")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_config=None,
    )