"""Configuración leída desde variables de entorno."""
from functools import lru_cache
from os import getenv


class Settings:
    """Configuración de la aplicación."""

    def __init__(self) -> None:
        self.app_name = getenv("APP_NAME", "API de Aprendices - Taller 1")
        self.mongodb_uri = getenv("MONGODB_URI", "").strip()
        self.mongodb_db = getenv("MONGODB_DB", "").strip() or "taller1_api"
        origins = getenv("CORS_ORIGINS", "*")
        self.cors_origins = [origin.strip() for origin in origins.split(",") if origin.strip()] or ["*"]


@lru_cache
def get_settings() -> Settings:
    """Devuelve una instancia única de la configuración."""
    return Settings()
