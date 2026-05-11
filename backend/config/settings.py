from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    database_url: str
    redis_url: str
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7
    smtp_server: str
    smtp_port: int = 587
    smtp_user: str
    smtp_password: str
    admin_email: str
    admin_password: str

    class Config:
        env_file = ".env"

settings = Settings()