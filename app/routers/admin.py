"""Административные маршруты: статистика и удаление любых задач."""
from collections import Counter

from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_storage, require_admin
from app.storage import TaskStorage

router = APIRouter(
    prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)]
)


@router.get("/stats")
def get_stats(store: TaskStorage = Depends(get_storage)) -> dict:
    tasks = store.list()
    return {
        "total_tasks": len(tasks),
        "by_status": dict(Counter(t["status"] for t in tasks)),
    }


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_any_task(
    task_id: int, store: TaskStorage = Depends(get_storage)
) -> None:
    """Администратор может удалить любую задачу независимо от владельца."""
    if not store.delete(task_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
