"""Repositorios de aprendices: en memoria y MongoDB."""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timezone
from re import escape
from typing import Any
from uuid import uuid4

from pymongo import MongoClient, ReturnDocument
from pymongo.errors import DuplicateKeyError

from .schemas import TraineeCreate, TraineeUpdate


class EmailAlreadyExistsError(Exception):
    """Se lanza cuando el correo ya está registrado."""


class TraineeRepository(ABC):
    """Contrato que deben cumplir los repositorios."""

    @abstractmethod
    def list(self, q: str | None = None, estado: str | None = None) -> list[dict[str, Any]]:
        ...

    @abstractmethod
    def get(self, trainee_id: str) -> dict[str, Any] | None:
        ...

    @abstractmethod
    def create(self, data: TraineeCreate) -> dict[str, Any]:
        ...

    @abstractmethod
    def update(self, trainee_id: str, data: TraineeUpdate) -> dict[str, Any] | None:
        ...

    @abstractmethod
    def delete(self, trainee_id: str) -> bool:
        ...


class InMemoryTraineeRepository(TraineeRepository):
    """Repositorio sencillo para desarrollo y pruebas."""

    def __init__(self) -> None:
        self._items: dict[str, dict[str, Any]] = {}

    def list(self, q: str | None = None, estado: str | None = None) -> list[dict[str, Any]]:
        items = list(self._items.values())
        if estado:
            items = [item for item in items if item["estado"] == estado]
        if q:
            needle = q.casefold()
            items = [
                item
                for item in items
                if any(
                    needle in str(item.get(field, "")).casefold()
                    for field in ("nombres", "apellidos", "email", "programa", "ficha")
                )
            ]
        return sorted(items, key=lambda item: item["fecha_registro"], reverse=True)

    def get(self, trainee_id: str) -> dict[str, Any] | None:
        return self._items.get(trainee_id)

    def create(self, data: TraineeCreate) -> dict[str, Any]:
        if self._email_en_uso(data.email):
            raise EmailAlreadyExistsError(data.email)
        item = data.model_dump()
        item["id"] = uuid4().hex
        item["fecha_registro"] = datetime.now(timezone.utc)
        self._items[item["id"]] = item
        return item

    def update(self, trainee_id: str, data: TraineeUpdate) -> dict[str, Any] | None:
        item = self._items.get(trainee_id)
        if item is None:
            return None
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if "email" in changes and self._email_en_uso(changes["email"], exclude_id=trainee_id):
            raise EmailAlreadyExistsError(changes["email"])
        item.update(changes)
        return item

    def delete(self, trainee_id: str) -> bool:
        return self._items.pop(trainee_id, None) is not None

    def _email_en_uso(self, email: str, exclude_id: str | None = None) -> bool:
        email = email.casefold()
        return any(
            item["email"].casefold() == email and item["id"] != exclude_id
            for item in self._items.values()
        )


class MongoTraineeRepository(TraineeRepository):
    """Repositorio respaldado por MongoDB."""

    def __init__(self, uri: str, db_name: str) -> None:
        self._client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        self._collection = self._client[db_name]["trainees"]
        self._collection.create_index("email", unique=True)

    def list(self, q: str | None = None, estado: str | None = None) -> list[dict[str, Any]]:
        query: dict[str, Any] = {}
        if estado:
            query["estado"] = estado
        if q:
            pattern = {"$regex": escape(q), "$options": "i"}
            query["$or"] = [
                {"nombres": pattern},
                {"apellidos": pattern},
                {"email": pattern},
                {"programa": pattern},
                {"ficha": pattern},
            ]
        cursor = self._collection.find(query).sort("fecha_registro", -1)
        return [self._to_dict(doc) for doc in cursor]

    def get(self, trainee_id: str) -> dict[str, Any] | None:
        doc = self._collection.find_one({"_id": trainee_id})
        return self._to_dict(doc) if doc else None

    def create(self, data: TraineeCreate) -> dict[str, Any]:
        item = data.model_dump()
        item["_id"] = uuid4().hex
        item["fecha_registro"] = datetime.now(timezone.utc)
        try:
            self._collection.insert_one(item)
        except DuplicateKeyError as exc:
            raise EmailAlreadyExistsError(data.email) from exc
        return self._to_dict(item)

    def update(self, trainee_id: str, data: TraineeUpdate) -> dict[str, Any] | None:
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if not changes:
            return self.get(trainee_id)
        try:
            doc = self._collection.find_one_and_update(
                {"_id": trainee_id},
                {"$set": changes},
                return_document=ReturnDocument.AFTER,
            )
        except DuplicateKeyError as exc:
            raise EmailAlreadyExistsError(changes.get("email", "")) from exc
        return self._to_dict(doc) if doc else None

    def delete(self, trainee_id: str) -> bool:
        return self._collection.delete_one({"_id": trainee_id}).deleted_count == 1

    @staticmethod
    def _to_dict(doc: dict[str, Any]) -> dict[str, Any]:
        item = dict(doc)
        item["id"] = str(item.pop("_id"))
        return item
