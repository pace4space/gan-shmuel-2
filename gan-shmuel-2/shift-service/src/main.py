import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from .config import settings
from .routers import shifts, operators
from .database import engine, Base
from .metrics import get_metrics, REQUEST_DURATION, record_request_metrics

# Database tables will be created by Docker initialization SQL script
# This avoids timing conflicts between SQLAlchemy and MySQL container startup

app = FastAPI(
    title=settings.title,
    description=settings.description,
    version=settings.version,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add metrics middleware
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """Record request metrics (duration and count)."""
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    REQUEST_DURATION.labels(
        method=request.method,
        endpoint=request.url.path,
        status_code=response.status_code
    ).observe(duration)
    record_request_metrics(request.method, request.url.path, response.status_code)
    return response

# Include routers
app.include_router(shifts.router, prefix="/shifts", tags=["shifts"])
app.include_router(operators.router, prefix="/operators", tags=["operators"])


@app.get("/")
async def root():
    return {"message": "Gan Shmuel Shift Management Service", "version": settings.version}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "shift-service", "version": settings.version}


@app.get("/metrics", response_class=PlainTextResponse, include_in_schema=False)
async def metrics():
    """Prometheus metrics endpoint."""
    return get_metrics()