"""Configuración común de las pruebas."""
import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_repository
from app.main import app
from app.repository import InMemoryTraineeRepository


@pytest.fixture()
def client():
    """Cliente de pruebas con un repositorio limpio en memoria."""
    repo = InMemoryTraineeRepository()
    app.dependency_overrides[get_repository] = lambda: repo
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def trainee_payload():
    """Datos válidos de un aprendiz."""
    return {
        "nombres": "Ana María",
        "apellidos": "Gómez Pérez",
        "email": "ana.gomez@example.com",
        "telefono": "+57 300 123 4567",
        "programa": "ADSO",
        "ficha": "3494620",
        "estado": "activo",
    }
