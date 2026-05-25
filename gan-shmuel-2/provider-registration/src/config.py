from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    db_host: str = Field(default="localhost", alias="DB_HOST")
    db_port: int = Field(default=5432, alias="DB_PORT")
    db_user: str = Field(default="root", alias="DB_USER")
    db_password: str = Field(default="", alias="DB_PASSWORD")
    db_name: str = Field(default="registrationdb", alias="DB_NAME")

    billing_service_url: str = Field(
        default="http://localhost:5002", alias="BILLING_SERVICE_URL"
    )
    billing_service_timeout: int = 10

    log_level: str = "INFO"
    app_host: str = "0.0.0.0"
    app_port: int = 5004
    debug: bool = False

    model_config = {"env_file": ".env", "case_sensitive": False, "populate_by_name": True}


settings = Settings()
