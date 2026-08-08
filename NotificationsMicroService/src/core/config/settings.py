from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "NotificationsMicroService"
    DEBUG: bool = False
    DATABASE_URL: str = (
        "postgresql+asyncpg://postgres:root@localhost:5432/NotificationsFA_DB"
    )
    JWT_SECRET: str = "default_secret"
    JWT_EXPIRES_IN: str = "1h"
    INTERNAL_API_KEY: str = ""

    USERS_SERVICE_URL: str = "http://localhost:8001"
    TICKETS_SERVICE_URL: str = "http://localhost:8002"
    NOTIFICATIONS_SERVICE_URL: str = "http://localhost:8003"
    AUDIT_LOGS_SERVICE_URL: str = "http://localhost:8004"

    BREVO_API_KEY: str = ""
    BREVO_SENDER_EMAIL: str = ""
    BREVO_SENDER_NAME: str = "Ticketing System"

    SMTP_HOST: str = "smtp-relay.brevo.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_SENDER_EMAIL: str = ""
    SMTP_SENDER_NAME: str = "Ticketing System"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
