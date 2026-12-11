from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session

from domain.pagination import decode_cursor, encode_cursor
from domain.pizzeria_tasks import (
    CursorTask,
    PizzeriaCreateTaskData,
    PizzeriaUpdateStatusTaskData,
    PizzeriaUpdateTaskData,
    TaskStatus,
)
from infrastructure.database.models.pizzeria_task import PizzeriaTask
from infrastructure.database.repositories import pizzeria_members as member_repo
from infrastructure.database.repositories import pizzeria_tasks as task_repo


def create_task(
    session: Session,
    task_data: PizzeriaCreateTaskData,
    pizzeria_id: int,
) -> PizzeriaTask:
    task = PizzeriaTask(pizzeria_id=pizzeria_id, **task_data.model_dump())
    try:
        if task_data.assigned_to_id is not None:
            pizzeria_member = member_repo.get_pizzeria_member(
                session=session,
                user_id=task_data.assigned_to_id,
                pizzeria_id=pizzeria_id,
            )

            if pizzeria_member is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Assigned user is not a member of the pizzeria",
                )

        task_repo.create_task(session, task)
        session.commit()
        session.refresh(task)

    except IntegrityError:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Pizzeria task violates a database constraint",
        )

    except SQLAlchemyError:
        session.rollback()
        raise

    return task


def get_task(
    session: Session,
    task_id: int,
    pizzeria_id: int,
) -> PizzeriaTask:

    task = task_repo.get_task(
        session=session,
        task_id=task_id,
        pizzeria_id=pizzeria_id,
    )

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Pizzeria task not found",
        )

    return task


def get_tasks(
    session: Session,
    pizzeria_id: int,
    limit: int = 20,
    offset: int = 0,
    sample_status: TaskStatus | None = None,
) -> list[PizzeriaTask]:
    tasks = task_repo.get_tasks(
        session=session,
        pizzeria_id=pizzeria_id,
        limit=limit,
        offset=offset,
        sample_status=sample_status,
    )

    return tasks


def get_tasks_by_cursor(
    session: Session,
    pizzeria_id: int,
    limit: int = 20,
    cursor_task_data: str | None = None,
    task_status: TaskStatus | None = None,
) -> tuple[list[PizzeriaTask], str | None]:
    cursor_task = (
        None
        if cursor_task_data is None
        else decode_cursor(cursor_task_data, CursorTask)
    )

    tasks = task_repo.get_tasks_by_cursor(
        session=session,
        pizzeria_id=pizzeria_id,
        limit=limit,
        cursor_task=cursor_task,
        task_status=task_status,
    )

    has_next = len(tasks) > limit
    page_tasks = tasks[:limit]
    next_cursor = None

    if has_next:
        last_task = page_tasks[-1]

        last_task_id = last_task.id  # for PyCharm warning

        if last_task_id is None:
            raise RuntimeError("Task ID was not generated")

        next_cursor = encode_cursor(
            data=CursorTask(id=last_task_id, created_at=last_task.created_at)
        )

    return page_tasks, next_cursor


def update_task(
    session: Session,
    task_id: int,
    pizzeria_id: int,
    update_data: PizzeriaUpdateTaskData,
) -> PizzeriaTask:
    data = update_data.model_dump(
        exclude_unset=True, exclude_none=True, exclude={"expected_version"}
    )

    try:
        if update_data.assigned_to_id is not None:
            pizzeria_member = member_repo.get_pizzeria_member(
                session=session,
                user_id=update_data.assigned_to_id,
                pizzeria_id=pizzeria_id,
            )

            if pizzeria_member is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Assigned user is not a member of the pizzeria",
                )

        pizzeria_task = task_repo.update_task(
            session=session,
            task_id=task_id,
            pizzeria_id=pizzeria_id,
            expected_version=update_data.expected_version,
            data=data,
        )

        if pizzeria_task is None:
            existing = task_repo.get_task(
                session=session,
                task_id=task_id,
                pizzeria_id=pizzeria_id,
            )

            session.rollback()

            if existing is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Pizzeria task not found",
                )

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Pizzeria task version conflict",
            )

        session.commit()
        session.refresh(pizzeria_task)

        return pizzeria_task

    except SQLAlchemyError:
        session.rollback()
        raise


def update_actor_task_status(
    session: Session,
    task_id: int,
    pizzeria_id: int,
    actor_id: int,
    update_data: PizzeriaUpdateStatusTaskData,
) -> PizzeriaTask:
    try:
        task = task_repo.update_actor_task_status(
            session=session,
            task_id=task_id,
            pizzeria_id=pizzeria_id,
            expected_version=update_data.expected_version,
            actor_id=actor_id,
            new_status=update_data.status,
        )

        if task is None:
            existing = task_repo.get_task(
                session=session,
                task_id=task_id,
                pizzeria_id=pizzeria_id,
            )

            if existing is None:
                error_code = status.HTTP_404_NOT_FOUND
                detail = "Pizzeria task not found"

            elif existing.assigned_to_id != actor_id:
                error_code = status.HTTP_403_FORBIDDEN
                detail = "Task is not assigned to this user"

            else:
                error_code = status.HTTP_409_CONFLICT
                detail = "Pizzeria task version conflict"

            session.rollback()

            raise HTTPException(
                status_code=error_code,
                detail=detail,
            )

        session.commit()
        session.refresh(task)

        return task

    except SQLAlchemyError:
        session.rollback()
        raise


def delete_task(session: Session, pizzeria_id: int, task_id: int) -> None:
    try:
        task = get_task(session, task_id, pizzeria_id)

        task_repo.delete_task(session, task)
        session.commit()

    except SQLAlchemyError:
        session.rollback()
        raise
