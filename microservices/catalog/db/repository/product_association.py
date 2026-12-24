from sqlmodel import Session, col, delete, select

from infrastructure.database.models.pizzeria_product import PizzeriaProduct


def create_product_association(
    session: Session,
    pizzeria_product: PizzeriaProduct,
) -> PizzeriaProduct:
    session.add(pizzeria_product)
    session.flush()

    return pizzeria_product


def get_product_association(
    session: Session, pizzeria_id: int, product_id: int
) -> PizzeriaProduct | None:

    statement = select(PizzeriaProduct).where(
        col(PizzeriaProduct.pizzeria_id) == pizzeria_id,
        col(PizzeriaProduct.product_id) == product_id,
    )

    return session.exec(statement).first()


def update_product_association(
    session: Session,
    pizzeria_product: PizzeriaProduct,
) -> PizzeriaProduct:

    session.add(pizzeria_product)
    session.flush()

    return pizzeria_product


def delete_product_association(
    session: Session, pizzeria_id: int, product_id: int
) -> bool:
    statement = delete(PizzeriaProduct).where(
        col(PizzeriaProduct.pizzeria_id) == pizzeria_id,
        col(PizzeriaProduct.product_id) == product_id,
    )

    result = session.exec(statement)

    return result.rowcount > 0
