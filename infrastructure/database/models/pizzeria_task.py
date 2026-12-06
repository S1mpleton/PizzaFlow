from datetime import datetime, timezone, date

from sqlmodel import SQLModel, Field

from domain.pizzeria_tasks import TaskStatus


class PizzeriaTask(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)

    pizzeria_id: int = Field(foreign_key="pizzeria.id")
    assigned_to_id: int | None = Field(
        default=None,
        foreign_key="user.id"
    )

    title: str = Field(index=True)
    description: str = Field(default="")
    status: TaskStatus = Field(default=TaskStatus.TODO)
    version: int = Field(default=1)

    start_date: date | None = None
    end_date: date | None = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )