"""Маршруты управления задачами текущего пользователя."""
from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_current_user, get_storage
from app.schemas import StatusUpdate, TaskCreate, TaskOut, User
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _get_own_task(task_id: int, user: User, store: TaskStorage) -> dict:
    """Возвращает задачу пользователя или 404, если её нет / она чужая."""
    task = store.get(task_id)
    if task is None or task["owner_id"] != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    return task


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    user: User = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> dict:
    return store.add({**payload.model_dump(), "owner_id": user.id})


@router.get("", response_model=list[TaskOut])
def list_tasks(
    status: str | None = None,
    min_priority: int | None = None,
    user: User = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> list[dict]:
    tasks = [t for t in store.list() if t["owner_id"] == user.id]
    if status is not None:
        tasks = [t for t in tasks if t["status"] == status]
    if min_priority is not None:
        tasks = [t for t in tasks if t["priority"] >= min_priority]
    return tasks


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    user: User = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> dict:
    return _get_own_task(task_id, user, store)


@router.patch("/{task_id}/status", response_model=TaskOut)
def update_task_status(
    task_id: int,
    payload: StatusUpdate,
    user: User = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> dict:
    task = _get_own_task(task_id, user, store)
    task["status"] = payload.status
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    user: User = Depends(get_current_user),
    store: TaskStorage = Depends(get_storage),
) -> None:
    _get_own_task(task_id, user, store)
    store.delete(task_id)
