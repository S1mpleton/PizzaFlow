from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from domain.pizzeria_tasks import TaskStatus


class PizzeriaCreateTaskRequest(BaseModel):
    title: str = Field(...)
    description: str = Field(...)
    status: TaskStatus = Field(default=TaskStatus.TODO)
    assigned_to_id: int | None = None


class PizzeriaUpdateTaskRequest(BaseModel):
    title: str | None = None
    description: str | None = None
    status: TaskStatus | None = None
    assigned_to_id: int | None = None
    expected_version: int = Field(ge=1)


class PizzeriaUpdateStatusTaskRequest(BaseModel):
    status: TaskStatus = Field(...)
    expected_version: int = Field(..., ge=1)


class PizzeriaTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(...)  # Maybe use title - user_id unique
    title: str = Field(...)
    description: str = Field(...)
    status: TaskStatus = Field(...)
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)
    version: int = Field(...)


class PizzeriaTaskPageResponse(BaseModel):
    tasks: list[PizzeriaTaskResponse]
    next_cursor: str | None = None
