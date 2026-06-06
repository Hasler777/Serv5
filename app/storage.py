"""Хранилище задач в памяти процесса."""


class TaskStorage:
    """Простое in-memory хранилище задач с автоинкрементом id."""

    def __init__(self) -> None:
        self._tasks: dict[int, dict] = {}
        self._next_id = 1

    def add(self, data: dict) -> dict:
        task = {"id": self._next_id, **data}
        self._tasks[self._next_id] = task
        self._next_id += 1
        return task

    def get(self, task_id: int) -> dict | None:
        return self._tasks.get(task_id)

    def list(self) -> list[dict]:
        return list(self._tasks.values())

    def delete(self, task_id: int) -> bool:
        return self._tasks.pop(task_id, None) is not None

    def clear(self) -> None:
        self._tasks.clear()
        self._next_id = 1


storage = TaskStorage()
