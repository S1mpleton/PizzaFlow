from datetime import datetime, timezone
from typing import List

from sqlalchemy import update
from sqlmodel import Session, select, or_, and_, asc, col

from domain.pizzeria_tasks import TaskStatus, CursorTask
from infrastructure.database.models.pizzeria_task import PizzeriaTask


def create_task(
        session: Session,
        task: PizzeriaTask,
) -> PizzeriaTask:
    session.add(task)
    session.flush()

    return task

def get_task(
        session: Session,
        task_id: int,
        pizzeria_id: int,
) -> PizzeriaTask | None:

    statement = select(PizzeriaTask).where(
        col(PizzeriaTask.id) == task_id,
        col(PizzeriaTask.pizzeria_id) == pizzeria_id,
    )

    return session.exec(statement).first()


def get_tasks(
        session: Session,
        pizzeria_id: int,
        limit: int = 20,
        offset: int = 0,
        sample_status: TaskStatus | None = None,
) -> List[PizzeriaTask]:
    statement = select(PizzeriaTask).where(
        col(PizzeriaTask.pizzeria_id) == pizzeria_id
    )

    if sample_status is not None:
        statement = statement.where(
            col(PizzeriaTask.status) == sample_status
        )

    statement = (
        statement
        .order_by(asc(PizzeriaTask.created_at), asc(PizzeriaTask.id))
        .offset(offset)
        .limit(limit)
    )

    tasks = session.exec(statement).all()

    return list(tasks)


def get_tasks_by_cursor(
        session: Session,
        pizzeria_id: int,
        limit: int = 20,
        cursor_task: CursorTask | None = None,
        task_status: TaskStatus | None = None,
) -> List[PizzeriaTask]:
    statement = select(PizzeriaTask).where(
        col(PizzeriaTask.pizzeria_id) == pizzeria_id
    )

    if task_status is not None:
        statement = statement.where(
            col(PizzeriaTask.status) == task_status
        )

    if cursor_task is not None:
        statement = statement.where(
            or_(
                col(PizzeriaTask.created_at) > cursor_task.created_at,
                and_(
                    col(PizzeriaTask.created_at) == cursor_task.created_at,
                    col(PizzeriaTask.id) > cursor_task.id
                )
            )
        )

    statement = (
        statement
        .order_by(
            asc(PizzeriaTask.created_at),
            asc(PizzeriaTask.id)
        )
        .limit(limit + 1)
    )

    tasks = session.exec(statement).all()

    return list(tasks)


def update_task(
        session: Session,
        task_id: int,
        pizzeria_id: int,
        expected_version: int,
        data: dict
) -> PizzeriaTask | None:
    stmt = (
        update(PizzeriaTask)
        .where(
            col(PizzeriaTask.id) == task_id,
            col(PizzeriaTask.pizzeria_id) == pizzeria_id,
            col(PizzeriaTask.version) == expected_version,
        )
        .values(
            **data,
            version=col(PizzeriaTask.version) + 1,
            updated_at=datetime.now(timezone.utc),
        )
        .returning(PizzeriaTask)
    )

    return session.scalar(stmt)


def update_actor_task_status(
        session: Session,
        task_id: int,
        pizzeria_id: int,
        expected_version: int,
        actor_id: int,
        new_status: TaskStatus
) -> PizzeriaTask | None:
    stmt = (
        update(PizzeriaTask)
        .where(
            col(PizzeriaTask.id) == task_id,
            col(PizzeriaTask.pizzeria_id) == pizzeria_id,
            col(PizzeriaTask.version) == expected_version,
            col(PizzeriaTask.assigned_to_id) == actor_id,
        )
        .values(
            status=new_status,
            version=col(PizzeriaTask.version) + 1,
            updated_at=datetime.now(timezone.utc),
        )
        .returning(PizzeriaTask)
    )

    return session.scalar(stmt)


def delete_task(
        session: Session,
        task: PizzeriaTask,
) -> None:
    session.delete(task)
