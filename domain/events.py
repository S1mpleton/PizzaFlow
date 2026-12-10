from datetime import UTC, datetime
from enum import StrEnum
from typing import Generic, TypeVar
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

T = TypeVar("T", bound=BaseModel)


class EventStreamType(StrEnum):
    TASK_SNAPSHOT = "task.snapshot"
    TASK_CREATED = "task.created"
    TASK_UPDATED = "task.updated"
    TASK_DELETED = "task.deleted"


class EventData(BaseModel, Generic[T]):
    id: UUID = Field(default_factory=uuid4)
    event_type: EventStreamType
    data: T
    sent_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
