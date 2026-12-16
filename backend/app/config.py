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

settings = Setting()