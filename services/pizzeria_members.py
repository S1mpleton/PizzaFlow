
from sqlmodel import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException, status

from domain.pizzeria_member import (
    CreatePizzeriaMemberData,
    UpdatePizzeriaMemberData,
)
from infrastructure.database.models.pizzeria_member import PizzeriaMember
from infrastructure.database.repositories import (
    pizzeria_members as member_repo,
)


def create_pizzeria_member(
    session: Session,
    data: CreatePizzeriaMemberData,
) -> PizzeriaMember:
    try:
        member = member_repo.create_pizzeria_member(
            session=session,
            user_id=data.user_id,
            pizzeria_id=data.pizzeria_id,
            role=data.role,
        )

        session.commit()
        session.refresh(member)

        return member

    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot add member: database constraint violation",
        )

    except SQLAlchemyError:
        session.rollback()
        raise


def get_pizzeria_memberships(
    session: Session,
    user_id: int,
) -> list[PizzeriaMember]:

    return member_repo.get_pizzeria_memberships(
        session=session,
        user_id=user_id,
    )


def get_pizzeria_member(
    session: Session,
    user_id: int,
    pizzeria_id: int,
) -> PizzeriaMember:

    member = member_repo.get_pizzeria_member(
        session=session,
        user_id=user_id,
        pizzeria_id=pizzeria_id,
    )

    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pizzeria member not found",
        )

    return member


def update_pizzeria_member(
    session: Session,
    pizzeria_id: int,
    user_id: int,
    expected_version: int,
    data: UpdatePizzeriaMemberData,
) -> PizzeriaMember:

    try:
        member = member_repo.update_pizzeria_member(
            session=session,
            pizzeria_id=pizzeria_id,
            user_id=user_id,
            expected_version=expected_version,
            role=data.role,
        )

        if member is None:
            existing = member_repo.get_pizzeria_member(
                session=session,
                user_id=user_id,
                pizzeria_id=pizzeria_id,
            )
             
            session.rollback()

            if existing is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Pizzeria member not found",
                )

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Pizzeria member version conflict",
            )

        session.commit()
        session.refresh(member)

        return member

    except SQLAlchemyError:
        session.rollback()
        raise


def delete_pizzeria_member(
    session: Session,
    pizzeria_id: int,
    user_id: int,
) -> None:

    try:
        deleted = member_repo.delete_pizzeria_member(
            session=session,
            pizzeria_id=pizzeria_id,
            user_id=user_id,
        )

        if not deleted:
            session.rollback()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pizzeria member not found",
            )

        session.commit()

    except SQLAlchemyError:
        session.rollback()
        raise
