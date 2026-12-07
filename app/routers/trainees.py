"""Rutas para gestionar aprendices."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from ..dependencies import get_repository
from ..repository import EmailAlreadyExistsError, TraineeRepository
from ..schemas import TraineeCreate, TraineeOut, TraineeUpdate

router = APIRouter(prefix="/trainees", tags=["Aprendices"])
Repository = Annotated[TraineeRepository, Depends(get_repository)]


@router.get("", response_model=list[TraineeOut], summary="Listar aprendices")
def listar_aprendices(
    repo: Repository,
    q: Annotated[
        str | None,
        Query(max_length=80, description="Busca por nombre, apellido, correo, programa o ficha"),
    ] = None,
    estado: Annotated[str | None, Query(pattern="^(activo|inactivo)$")] = None,
) -> list[dict]:
    return repo.list(q=q, estado=estado)


@router.get("/{trainee_id}", response_model=TraineeOut, summary="Obtener un aprendiz")
def obtener_aprendiz(trainee_id: str, repo: Repository) -> dict:
    item = repo.get(trainee_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aprendiz no encontrado")
    return item


@router.post(
    "",
    response_model=TraineeOut,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un aprendiz",
)
def crear_aprendiz(data: TraineeCreate, repo: Repository) -> dict:
    try:
        return repo.create(data)
    except EmailAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El correo {exc} ya está registrado",
        ) from exc


@router.put("/{trainee_id}", response_model=TraineeOut, summary="Reemplazar un aprendiz")
def reemplazar_aprendiz(trainee_id: str, data: TraineeCreate, repo: Repository) -> dict:
    try:
        item = repo.update(trainee_id, TraineeUpdate(**data.model_dump()))
    except EmailAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El correo {exc} ya está registrado",
        ) from exc
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aprendiz no encontrado")
    return item


@router.patch(
    "/{trainee_id}",
    response_model=TraineeOut,
    summary="Actualizar parcialmente un aprendiz",
)
def actualizar_aprendiz(trainee_id: str, data: TraineeUpdate, repo: Repository) -> dict:
    if not data.model_dump(exclude_unset=True, exclude_none=True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se enviaron campos para actualizar",
        )
    try:
        item = repo.update(trainee_id, data)
    except EmailAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"El correo {exc} ya está registrado",
        ) from exc
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aprendiz no encontrado")
    return item


@router.delete(
    "/{trainee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar un aprendiz",
)
def eliminar_aprendiz(trainee_id: str, repo: Repository) -> None:
    if not repo.delete(trainee_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aprendiz no encontrado")
