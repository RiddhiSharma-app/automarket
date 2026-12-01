from typing import List

from pydantic import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "AutoMarket API"
    ENVIRONMENT: str = "development"
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "postgresql://automarket:automarket@localhost:5432/automarket"
    SQL_ECHO: bool = False
    REDIS_URL: str = "redis://localhost:6379/0"

    SECRET_KEY: str = "dev-secret-key-do-not-use-in-prod"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    CORS_ORIGINS: List[str] = ["*"]

    CRM_URL: str = "http://crm-stub:8081/api/leads"
    CRM_API_KEY: str = "dev-crm-key"
    CRM_TIMEOUT: int = 10

    ALERT_CHECK_INTERVAL_MINUTES: int = 15
    EMAIL_FROM: str = "alerts@automarket.co.uk"
    SITE_URL: str = "https://www.automarket.co.uk"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
