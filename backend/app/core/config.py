from pydantic_settings import BaseSettings
from typing import Optional, List
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Aruba Central Portal"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/aruba_portal"

    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None

    # Aruba Central API
    ARUBA_CENTRAL_BASE_URL: str = "https://apigw-prod2.central.arubanetworks.com"
    ARUBA_CLIENT_ID: Optional[str] = None
    ARUBA_CLIENT_SECRET: Optional[str] = None
    ARUBA_CUSTOMER_ID: Optional[str] = None

    # HPE Greenlake
    HPE_GREENLAKE_BASE_URL: str = "https://global.api.greenlake.hpe.com"
    HPE_CLIENT_ID: Optional[str] = None
    HPE_CLIENT_SECRET: Optional[str] = None

    # SAML 2.0
    SAML_ENABLED: bool = False
    SAML_METADATA_URL: Optional[str] = None
    SAML_ENTITY_ID: Optional[str] = None
    SAML_ACS_URL: Optional[str] = None

    # TACACS+
    TACACS_ENABLED: bool = False
    TACACS_HOST: Optional[str] = None
    TACACS_PORT: int = 49
    TACACS_SECRET: Optional[str] = None

    # Email (for reports)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: Optional[str] = None

    # File Storage
    UPLOAD_DIR: str = "/app/uploads"
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB

    # Celery
    CELERY_BROKER_URL: str = "redis://redis:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/1"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
