from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session

from infrastructure.database.models.product import Product
from infrastructure.database.repositories import products as product_repo
from services import categories as category_service


def create_product(
    session: Session,
    product: Product,
) -> Product:
    category_service.get_category(
        session=session,
        category_id=product.category_id,
    )

    try:
        product_repo.create_product(
            session=session,
            product=product,
        )

        session.commit()
        session.refresh(product)

        return product

    except IntegrityError:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product violates a database constraint",
        )

    except SQLAlchemyError:
        session.rollback()
        raise


def get_product(
    session: Session,
    product_id: int,
) -> Product:
    product = product_repo.get_product(
        session=session,
        product_id=product_id,
    )

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    return product


def get_all_products(
    session: Session,
) -> list[Product]:
    return product_repo.get_all_products(session=session)


def update_product(
    session: Session,
    product_id: int,
    expected_version: int,
    data: dict,
) -> Product:
    if not data:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No fields to update",
        )

    for field in ("category_id", "name", "description"):
        if field in data and data[field] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"{field} cannot be null",
            )

    if "category_id" in data:
        category_service.get_category(
            session=session,
            category_id=data["category_id"],
        )

    try:
        product = product_repo.update_product(
            session=session,
            product_id=product_id,
            expected_version=expected_version,
            data=data,
        )

        if product is None:
            existing = product_repo.get_product(
                session=session,
                product_id=product_id,
            )

            session.rollback()

            if existing is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Product not found",
                )

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Product version conflict",
            )

        session.commit()
        session.refresh(product)

        return product

    except IntegrityError:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product violates a database constraint",
        )

    except SQLAlchemyError:
        session.rollback()
        raise


def delete_product(
    session: Session,
    product_id: int,
) -> None:
    try:
        deleted = product_repo.delete_product(
            session=session,
            product_id=product_id,
        )

        if not deleted:
            session.rollback()

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )

        session.commit()

    except IntegrityError:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product cannot be deleted",
        )

    except SQLAlchemyError:
        session.rollback()
        raise
