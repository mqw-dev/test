from __future__ import annotations

from threading import RLock

from app.schemas import Task


class InMemoryTaskStore:
    """Simple in-memory task store."""

    def __init__(self) -> None:
        self._tasks: dict[str, Task] = {}
        self._lock = RLock()

    def create(self, task: Task) -> Task:
        with self._lock:
            self._tasks[task.task_id] = task
        return task

    def update(self, task: Task) -> Task:
        with self._lock:
            self._tasks[task.task_id] = task
        return task

    def get(self, task_id: str) -> Task | None:
        with self._lock:
            return self._tasks.get(task_id)

