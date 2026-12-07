"""Esquemas de entrada y salida de la API."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

Estado = Literal["activo", "inactivo"]


def _validar_telefono(value: str) -> str:
    limpio = value.replace(" ", "").replace("-", "").replace("+", "")
    if not limpio.isdigit():
        raise ValueError("El teléfono solo puede contener números, espacios, guiones o el signo +.")
    if not 7 <= len(limpio) <= 15:
        raise ValueError("El teléfono debe tener entre 7 y 15 dígitos.")
    return value


class TraineeBase(BaseModel):
    """Campos comunes de un aprendiz."""

    nombres: str = Field(..., min_length=2, max_length=80, examples=["Ana María"])
    apellidos: str = Field(..., min_length=2, max_length=80, examples=["Gómez Pérez"])
    email: EmailStr = Field(..., examples=["ana.gomez@example.com"])
    telefono: str = Field(..., min_length=7, max_length=20, examples=["+57 300 123 4567"])
    programa: str = Field(..., min_length=3, max_length=120, examples=["ADSO"])
    ficha: str = Field(..., min_length=3, max_length=20, examples=["3494620"])
    estado: Estado = Field(default="activo", examples=["activo"])

    @field_validator("telefono")
    @classmethod
    def validar_telefono(cls, value: str) -> str:
        return _validar_telefono(value)


class TraineeCreate(TraineeBase):
    """Datos para crear un aprendiz."""


class TraineeUpdate(BaseModel):
    """Datos para actualizar parcialmente un aprendiz."""

    nombres: Optional[str] = Field(None, min_length=2, max_length=80)
    apellidos: Optional[str] = Field(None, min_length=2, max_length=80)
    email: Optional[EmailStr] = None
    telefono: Optional[str] = Field(None, min_length=7, max_length=20)
    programa: Optional[str] = Field(None, min_length=3, max_length=120)
    ficha: Optional[str] = Field(None, min_length=3, max_length=20)
    estado: Optional[Estado] = None

    @field_validator("telefono")
    @classmethod
    def validar_telefono(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        return _validar_telefono(value)


class TraineeOut(TraineeBase):
    """Representación de un aprendiz guardado."""

    id: str
    fecha_registro: datetime

    model_config = ConfigDict(from_attributes=True)
