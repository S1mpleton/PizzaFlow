from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    TODO = "todo"
    DOING = "doing"
    DONE = "done"


class PizzeriaCreateTaskData(BaseModel):
    title: str = Field(...)
    description: str = Field(...)
    status: TaskStatus = Field(default=TaskStatus.TODO)
    assigned_to_id: int | None = None


class PizzeriaUpdateTaskData(BaseModel):
    title: str | None = Field(None)
    description: str | None = Field(None)
    status: TaskStatus | None = Field(None)
    assigned_to_id: int | None = None
    expected_version: int = Field(..., ge=1)


class PizzeriaUpdateStatusTaskData(BaseModel):
    status: TaskStatus = Field(...)
    expected_version: int = Field(..., ge=1)


class CursorTask(BaseModel):
    id: int = Field(strict=True)
    created_at: datetime = Field(...)
