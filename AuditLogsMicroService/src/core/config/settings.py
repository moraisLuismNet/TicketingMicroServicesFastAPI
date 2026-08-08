from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "AuditLogsMicroService"
    DEBUG: bool = False
    DATABASE_URL: str = "postgresql+asyncpg://postgres:root@localhost:5432/AuditlogsFA_DB"
    JWT_SECRET: str = "default_secret"
    JWT_EXPIRES_IN: str = "1h"
    INTERNAL_API_KEY: str = ""

    USERS_SERVICE_URL: str = "http://localhost:8001"
    TICKETS_SERVICE_URL: str = "http://localhost:8002"
    NOTIFICATIONS_SERVICE_URL: str = "http://localhost:8003"
    AUDIT_LOGS_SERVICE_URL: str = "http://localhost:8004"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
