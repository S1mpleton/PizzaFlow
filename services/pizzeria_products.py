from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session

from domain.pizzeria_products import PizzeriaProductCreateData
from infrastructure.database.models.pizzeria_product import PizzeriaProduct
from infrastructure.database.repositories import (
    pizzeria_products as pizzeria_product_repo,
)


def create_pizzeria_product(
    session: Session,
    pizzeria_product_data: PizzeriaProductCreateData,
) -> PizzeriaProduct:
    pizzeria_product = PizzeriaProduct(**pizzeria_product_data.model_dump())
    try:
        pizzeria_product_repo.create_pizzeria_product(session, pizzeria_product)
        session.commit()
        session.refresh(pizzeria_product)

    except IntegrityError:
        session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Pizzeria product violates a database constraint",
        )

    except SQLAlchemyError:
        session.rollback()
        raise

    return pizzeria_product


def get_pizzeria_product(
    session: Session,
    pizzeria_id: int,
    product_id: int,
) -> PizzeriaProduct:

    pizzeria_product = pizzeria_product_repo.get_pizzeria_product(
        session=session, pizzeria_id=pizzeria_id, product_id=product_id
    )

    if pizzeria_product is None:
        raise HTTPException(
            status_code=404,
            detail="Pizzeria product not found",
        )

    return pizzeria_product


def delete_pizzeria_product(
    session: Session, pizzeria_id: int, product_id: int
) -> None:
    try:
        pizzeria_product = get_pizzeria_product(
            session=session, pizzeria_id=pizzeria_id, product_id=product_id
        )

        pizzeria_product_repo.delete_pizzeria_product(
            session=session, pizzeria_product=pizzeria_product
        )
        session.commit()

    except SQLAlchemyError:
        session.rollback()
        raise
