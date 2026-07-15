from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskCreateResponse(BaseModel):
    task_id: str


class TaskResponse(BaseModel):
    task_id: str
    status: TaskStatus
    filename: str
    created_at: datetime
    updated_at: datetime
    error: str | None = None
    result_markdown: str | None = None


class TaskRecord(BaseModel):
    task_id: str
    status: TaskStatus
    filename: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    error: str | None = None
    result_markdown: str | None = None
    source_text_path: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    def to_response(self) -> TaskResponse:
        return TaskResponse(
            task_id=self.task_id,
            status=self.status,
            filename=self.filename,
            created_at=self.created_at,
            updated_at=self.updated_at,
            error=self.error,
            result_markdown=self.result_markdown,
        )
