from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from .config import settings
from .routers import shifts, operators
from .database import engine, Base
from .metrics import get_metrics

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