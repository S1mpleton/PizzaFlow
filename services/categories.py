from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session

from infrastructure.database.models.category import Category
from infrastructure.database.repositories import categories as category_repo


def create_category(
    session: Session,
    name: str,
) -> Category:
    try:
        category = category_repo.create_category(
            session=session,
            name=name,
        )

        session.commit()
        session.refresh(category)

        return category

    except IntegrityError:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category violates a database constraint",
        )

    except SQLAlchemyError:
        session.rollback()
        raise


def get_category(
    session: Session,
    category_id: int,
) -> Category:
    category = category_repo.get_category(
        session=session,
        category_id=category_id,
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    return category


def get_all_categories(
    session: Session,
) -> list[Category]:
    return category_repo.get_all_categories(
        session=session,
    )


def update_category(
    session: Session,
    category_id: int,
    expected_version: int,
    name: str,
) -> Category:
    try:
        category = category_repo.update_category(
            session=session,
            category_id=category_id,
            expected_version=expected_version,
            data={"name": name},
        )

        if category is None:
            existing = category_repo.get_category(
                session=session,
                category_id=category_id,
            )

            session.rollback()

            if existing is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Category not found",
                )

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category version conflict",
            )

        session.commit()
        session.refresh(category)

        return category

    except IntegrityError:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category violates a database constraint",
        )

    except SQLAlchemyError:
        session.rollback()
        raise


def delete_category(
    session: Session,
    category_id: int,
) -> None:
    try:
        deleted = category_repo.delete_category(
            session=session,
            category_id=category_id,
        )

        if not deleted:
            session.rollback()

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )

        session.commit()

    except IntegrityError:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category cannot be deleted",
        )

    except SQLAlchemyError:
        session.rollback()
        raise
