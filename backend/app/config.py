from datetime import date
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Setting(BaseSettings):
    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parent.parent / ".env", extra="ignore")
    database_URL: str
    secret_key: str = Field(min_length=32)
    session_minutes: int = 480
    maxLoginFails: int = 5
    lockoutMinutes: int = 15
    cookie_secure: bool = False
    inventoryDate: date | None = None
    self_service_password_roles: str = "admin,staff"
    notify_webhook_url: str | None = None 
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from: str | None = None
    smtp_starttls: bool = True

settings = Setting()