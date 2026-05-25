from importlib.metadata import version as get_version
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    database_url: str = "mysql+pymysql://shift_user:shift_pass@localhost:3308/shift_db"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # External Services
    weight_service_url: str = "http://localhost:5001"
    billing_service_url: str = "http://localhost:5002"
    
    # API Settings
    title: str = "Gan Shmuel Shift Management Service"
    description: str = "Operator shift tracking and performance metrics"
    
    @property
    def version(self) -> str:
        """Get version from package metadata."""
        return get_version("shift-service")
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    
    class Config:
        env_file = ".env"


settings = Settings()