"""Punto de entrada de la API de aprendices."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import trainees

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "API REST para gestionar aprendices del SENA. "
        "Incluye CRUD, validación con Pydantic y documentación automática."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials="*" not in settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(trainees.router, prefix="/api/v1")


@app.get("/", tags=["Inicio"], summary="Información de la API")
def inicio() -> dict[str, str]:
    return {
        "mensaje": "API de Aprendices - Taller 1",
        "documentacion": "/docs",
        "redoc": "/redoc",
        "version": "1.0.0",
    }


@app.get("/health", tags=["Salud"], summary="Estado del servicio")
def salud() -> dict[str, str]:
    return {
        "estado": "ok",
        "almacenamiento": "mongodb" if settings.mongodb_uri else "memoria",
    }
