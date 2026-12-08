
# backend/api/main.py

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.core.config import get_settings
from backend.core.constants import LANGUAGES
from backend.core.exceptions import ITTermsAIError
from backend.utils.logging import setup_logging


setup_logging()

logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown."""

    logger.info("=" * 60)
    logger.info("%s starting...", settings.PROJECT_NAME)
    logger.info("Debug mode: %s", settings.DEBUG)
    logger.info("LLM backend: %s", settings.LLM_BACKEND)
    logger.info("LLM model: %s", settings.LLM_MODEL)
    logger.info("=" * 60)

    # Step 3: database initialization
    # Step 7: RAG and embeddings initialization

    try:
        yield
    finally:
        logger.info("=" * 60)
        logger.info("%s stopped", settings.PROJECT_NAME)
        logger.info("=" * 60)


app = FastAPI(
    title=settings.PROJECT_NAME,
    debug=settings.DEBUG,
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=(
        ["*"] if settings.DEBUG
        else settings.cors_origins_list
    ),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ITTermsAIError)
async def application_exception_handler(
    request: Request,
    exc: ITTermsAIError,
) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.to_dict(),
    )


@app.get("/")
async def root():
    return {
        "message": f"{settings.PROJECT_NAME} is running!"
    }


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.get("/languages")
async def languages():
    return {"languages": LANGUAGES}
