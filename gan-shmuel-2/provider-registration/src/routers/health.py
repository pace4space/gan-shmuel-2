from importlib.metadata import version, PackageNotFoundError
from fastapi import APIRouter
from ..models.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_endpoint() -> HealthResponse:
    try:
        svc_version = version("provider-registration")
    except PackageNotFoundError:
        svc_version = "dev"
    return HealthResponse(
        status="healthy",
        service="provider-registration-service",
        version=svc_version,
    )
