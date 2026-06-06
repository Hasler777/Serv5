"""Pydantic-схемы приложения."""
from typing import Literal

from pydantic import BaseModel, Field

TaskStatus = Literal["todo", "in_progress", "done"]


class TaskCreate(BaseModel):
    """Тело запроса на создание задачи."""

    title: str = Field(min_length=3, max_length=80)
    description: str | None = None
    status: TaskStatus = "todo"
    priority: int = Field(ge=1, le=5)


class TaskOut(BaseModel):
    """Задача в ответе API."""

    id: int
    title: str
    description: str | None = None
    status: TaskStatus
    priority: int
    owner_id: int


class StatusUpdate(BaseModel):
    """Тело запроса на изменение статуса задачи."""

    status: TaskStatus


class User(BaseModel):
    """Текущий пользователь, полученный из заголовков."""

    id: int
    role: str = "user"


class RoomUsers(BaseModel):
    """Список активных пользователей комнаты."""

    room_id: str
    users: list[str]
