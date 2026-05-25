import logging
import time
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse

from .config import settings
from .database import initialize_pool, close_pool
from .routers import health, candidates
from .metrics import get_metrics, REQUEST_DURATION, record_request_metrics
from .utils.exceptions import (
    RegistrationServiceException,
    NotFoundError,
    DuplicateError,
    ValidationError,
    AlreadyApprovedError,
    BillingServiceError,
)

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("registration_service")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Starting Provider Registration Service...")
    try:
        await initialize_pool()
        logger.info("Provider Registration Service started successfully")
    except Exception as e:
        logger.error("Failed to start: %s", e)
        raise
    yield
    logger.info("Shutting down Provider Registration Service...")
    await close_pool()


app = FastAPI(
    title="Gan Shmuel Provider Registration Service",
    description="Supplier candidate registration and approval pipeline",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):  # type: ignore[no-untyped-def]
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    REQUEST_DURATION.labels(
        method=request.method,
        endpoint=request.url.path,
        status_code=response.status_code,
    ).observe(duration)
    record_request_metrics(request.method, request.url.path, response.status_code)
    return response


app.include_router(health.router, tags=["Health"])
app.include_router(candidates.router, tags=["Candidates"])


@app.get("/metrics", response_class=PlainTextResponse, include_in_schema=False)
async def metrics_endpoint() -> PlainTextResponse:
    return PlainTextResponse(get_metrics())


@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"error": str(exc)})


@app.exception_handler(DuplicateError)
async def duplicate_handler(request: Request, exc: DuplicateError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"error": str(exc)})


@app.exception_handler(AlreadyApprovedError)
async def already_approved_handler(
    request: Request, exc: AlreadyApprovedError
) -> JSONResponse:
    return JSONResponse(status_code=409, content={"error": str(exc)})


@app.exception_handler(ValidationError)
async def validation_handler(request: Request, exc: ValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"error": str(exc)})


@app.exception_handler(BillingServiceError)
async def billing_error_handler(
    request: Request, exc: BillingServiceError
) -> JSONResponse:
    return JSONResponse(status_code=502, content={"error": str(exc)})


@app.exception_handler(RegistrationServiceException)
async def general_handler(
    request: Request, exc: RegistrationServiceException
) -> JSONResponse:
    return JSONResponse(status_code=500, content={"error": "Internal server error"})
