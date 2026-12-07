"""Dependencias compartidas de la API."""
from functools import lru_cache

from .config import get_settings
from .repository import InMemoryTraineeRepository, MongoTraineeRepository, TraineeRepository


@lru_cache
def get_repository() -> TraineeRepository:
    """Devuelve el repositorio configurado.

    Si existe ``MONGODB_URI`` usa MongoDB; de lo contrario usa memoria,
    lo que permite ejecutar y probar el proyecto sin una base de datos externa.
    """
    settings = get_settings()
    if settings.mongodb_uri:
        return MongoTraineeRepository(settings.mongodb_uri, settings.mongodb_db)
    return InMemoryTraineeRepository()
