import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.core.config import get_settings
from backend.core.constants import LANGUAGES
from backend.core.exceptions import ITTermsAIError
from backend.utils.logging import setup_logging
from backend.db.session import init_db, async_engine
from backend.api.routes import health

setup_logging()
logger = logging.getLogger(__name__)
settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info('%s starting...', settings.PROJECT_NAME)
    await init_db()
    try:
        yield
    finally:
        await async_engine.dispose()
        logger.info('%s stopped', settings.PROJECT_NAME)

app = FastAPI(title=settings.PROJECT_NAME, version='0.2.0', debug=settings.DEBUG, lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=['*'] if settings.DEBUG else settings.cors_origins_list, allow_credentials=False, allow_methods=['*'], allow_headers=['*'])

@app.exception_handler(ITTermsAIError)
async def application_exception_handler(request: Request, exc: ITTermsAIError) -> JSONResponse:
    logger.warning('Application exception: %s', exc.code)
    return JSONResponse(status_code=exc.status_code, content=exc.to_dict())

@app.get('/')
async def root():
    return {'message': f'{settings.PROJECT_NAME} is running!'}

@app.get('/healthz')
async def healthz():
    return {'status':'ok'}

@app.get('/languages')
async def languages():
    return {'languages': LANGUAGES}

app.include_router(health.router)
from backend.api.routes import auth
app.include_router(auth.router)
from backend.api.routes import explain, terms, admin
app.include_router(explain.router)
app.include_router(terms.router)
app.include_router(admin.router)

from backend.api.routes import hitl
app.include_router(hitl.router)
from backend.api.routes import retrieval_debug
app.include_router(retrieval_debug.router)
