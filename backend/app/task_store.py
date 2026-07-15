from __future__ import annotations

import threading
from datetime import datetime
from typing import Callable

from .models import TaskRecord, TaskStatus


class InMemoryTaskStore:
    def __init__(self) -> None:
        self._tasks: dict[str, TaskRecord] = {}
        self._lock = threading.Lock()

    def create(self, task: TaskRecord) -> TaskRecord:
        with self._lock:
            self._tasks[task.task_id] = task
            return task

    def get(self, task_id: str) -> TaskRecord | None:
        with self._lock:
            return self._tasks.get(task_id)

    def update(self, task_id: str, **changes) -> TaskRecord | None:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                return None
            updated = task.model_copy(update={**changes, "updated_at": datetime.utcnow()})
            self._tasks[task_id] = updated
            return updated

    def set_status(self, task_id: str, status: TaskStatus, **extra) -> TaskRecord | None:
        return self.update(task_id, status=status, **extra)


task_store = InMemoryTaskStore()


def run_in_background(worker: Callable[[], None]) -> None:
    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
