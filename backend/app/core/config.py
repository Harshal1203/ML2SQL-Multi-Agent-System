# backend/app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "NL2SQL Multi-Agent System"
    GOOGLE_API_KEY: str
    APP_DATABASE_URL: str
    TARGET_DATABASE_URL: str

    class Config:
        env_file = ".env"

settings = Settings()