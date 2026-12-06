from fastapi import HTTPException, status
from sqlmodel import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from domain.pizzerias import CreatePizzeriaData, UpdatePizzeriaData
from infrastructure.database.repositories import pizzerias as pizzeria_repo
from infrastructure.database.models.pizzeria import Pizzeria


def create_pizzeria(
        session: Session,
        create_pizzeria_data: CreatePizzeriaData,
) -> Pizzeria:
    
    try:
        pizzeria = pizzeria_repo.create_pizzeria(
            session=session,
            name=create_pizzeria_data.name,
            address=create_pizzeria_data.address,
        )
        session.commit()
        session.refresh(pizzeria)

    except IntegrityError:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Pizzeria violates a database constraint",
        )

    except SQLAlchemyError:
        session.rollback()
        raise

    return pizzeria


def update_pizzeria(
    session: Session,
    pizzeria_id: int,
    expected_version: int,
    update_pizzeria_data: UpdatePizzeriaData,
) -> Pizzeria:

    data = update_pizzeria_data.model_dump(
        exclude_unset=True,
        exclude_none=True,
    )

    if not data:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="No fields to update",
        )

    try:
        pizzeria = pizzeria_repo.update_pizzeria(
            session=session,
            pizzeria_id=pizzeria_id,
            expected_version=expected_version,
            data=data,
        )

        if pizzeria is None:
            existing = pizzeria_repo.get_pizzeria(
                session=session,
                pizzeria_id=pizzeria_id,
            )

            session.rollback()

            if existing is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Pizzeria not found",
                )

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Pizzeria version conflict",
            )

        session.commit()
        session.refresh(pizzeria)

        return pizzeria

    except SQLAlchemyError:
        session.rollback()
        raise


def get_pizzeria(
        session: Session,
        pizzeria_id: int,
) -> Pizzeria:
    try:
        pizzeria = pizzeria_repo.get_pizzeria(
            session=session,
            pizzeria_id=pizzeria_id,
        )

    except SQLAlchemyError:
        session.rollback()
        raise

    if pizzeria is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pizzeria not found",
        )

    return pizzeria


def get_all_pizzerias(
        session: Session,
) -> list[Pizzeria]:
    try:
        pizzerias = pizzeria_repo.get_all_pizzerias(
            session=session,
        )

    except SQLAlchemyError:
        session.rollback()
        raise

    return pizzerias


def delete_pizzeria(
    session: Session,
    pizzeria_id: int,
) -> None:
    try:
        deleted = pizzeria_repo.delete_pizzeria(
            session=session,
            pizzeria_id=pizzeria_id,
        )

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Pizzeria not found",
            )

        session.commit()

    except SQLAlchemyError:
        session.rollback()
        raise




    
    
    