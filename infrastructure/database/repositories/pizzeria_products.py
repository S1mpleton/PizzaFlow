from sqlmodel import Session, col, select

from infrastructure.database.models.pizzeria_product import PizzeriaProduct


def create_pizzeria_product(
    session: Session,
    pizzeria_product: PizzeriaProduct,
) -> PizzeriaProduct:
    session.add(pizzeria_product)
    session.flush()

    return pizzeria_product


def get_pizzeria_product(
    session: Session, pizzeria_id: int, product_id: int
) -> PizzeriaProduct | None:

    statement = select(PizzeriaProduct).where(
        col(PizzeriaProduct.pizzeria_id) == pizzeria_id,
        col(PizzeriaProduct.product_id) == product_id,
    )

    return session.exec(statement).first()


def delete_pizzeria_product(
    session: Session,
    pizzeria_product: PizzeriaProduct,
) -> None:
    session.delete(pizzeria_product)
