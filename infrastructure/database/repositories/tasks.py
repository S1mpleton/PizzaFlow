from datetime import datetime, timezone
from typing import List

from sqlalchemy import update
from sqlmodel import Session, select, or_, and_, asc, col

from domain.tasks import TaskStatus, CursorTask
from infrastructure.database.models.task import Task


def create_task(
        session: Session,
        task: Task,
) -> Task:
    session.add(task)
    session.flush()

    return task

def get_task(
        session: Session,
        task_id: int,
        pizzeria_id: int,
) -> Task | None:

    statement = select(Task).where(
        col(Task.id) == task_id,
        col(Task.pizzeria_id) == pizzeria_id,
    )

    return session.exec(statement).first()


def get_tasks(
        session: Session,
        pizzeria_id: int,
        limit: int = 20,
        offset: int = 0,
        sample_status: TaskStatus | None = None,
) -> List[Task]:
    statement = select(Task).where(
        col(Task.pizzeria_id) == pizzeria_id
    )

    if sample_status is not None:
        statement = statement.where(
            col(Task.status) == sample_status
        )

    statement = (
        statement
        .order_by(asc(Task.created_at), asc(Task.id))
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
) -> List[Task]:
    statement = select(Task).where(
        col(Task.pizzeria_id) == pizzeria_id
    )

    if task_status is not None:
        statement = statement.where(
            col(Task.status) == task_status
        )

    if cursor_task is not None:
        statement = statement.where(
            or_(
                col(Task.created_at) > cursor_task.created_at,
                and_(
                    col(Task.created_at) == cursor_task.created_at,
                    col(Task.id) > cursor_task.id
                )
            )
        )

    statement = (
        statement
        .order_by(
            asc(Task.created_at),
            asc(Task.id)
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
) -> bool:
    stmt = (
        update(Task)
        .where(
            col(Task.id) == task_id,
            col(Task.pizzeria_id) == pizzeria_id,
            col(Task.version) == expected_version,
        )
        .values(
            **data,
            version=col(Task.version) + 1,
            updated_at=datetime.now(timezone.utc),
        )
        .returning(Task)
    )

    task = session.scalar(stmt)

    if task is None:
        session.rollback()
        return False

    session.commit()
    return True




def delete_task(
        session: Session,
        task: Task,
) -> None:
    session.delete(task)
