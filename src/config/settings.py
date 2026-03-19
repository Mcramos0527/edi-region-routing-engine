"""
Application settings.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "EDI Region Routing Engine"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    DEFAULT_REGION: str = "R999"
    DEFAULT_ENTITY: str = "Unassigned"

    class Config:
        env_file = ".env"


settings = Settings()
