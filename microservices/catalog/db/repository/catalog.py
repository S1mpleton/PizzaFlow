from sqlmodel import Session, col, select

from infrastructure.database.models.pizzeria_product import PizzeriaProduct
from infrastructure.database.models.product import Product


def get_catalog_item(
    session: Session,
    pizzeria_id: int,
    product_id: int,
) -> tuple[Product, PizzeriaProduct] | None:

    statement = (
        select(Product, PizzeriaProduct)
        .select_from(PizzeriaProduct)
        .join(
            Product,
            col(Product.id) == col(PizzeriaProduct.product_id),
        )
        .where(
            col(PizzeriaProduct.pizzeria_id) == pizzeria_id,
            col(PizzeriaProduct.product_id) == product_id,
        )
    )

    result = session.exec(statement).one_or_none()

    if result is None:
        return None

    product, menu_product = result

    return product, menu_product


def get_catalog_items(
    session: Session,
    pizzeria_id: int,
) -> list[tuple[Product, PizzeriaProduct]]:

    statement = (
        select(Product, PizzeriaProduct)
        .select_from(PizzeriaProduct)
        .join(
            Product,
            col(Product.id) == col(PizzeriaProduct.product_id),
        )
        .where(col(PizzeriaProduct.pizzeria_id) == pizzeria_id)
        .order_by(col(Product.id).asc())
    )

    results = session.exec(statement).all()

    return [(product, pizzeria_product) for product, pizzeria_product in results]


def get_catalog_items_by_product_ids(
    session: Session,
    pizzeria_id: int,
    product_ids: list[int],
) -> list[tuple[Product, PizzeriaProduct]]:

    statement = (
        select(Product, PizzeriaProduct)
        .select_from(PizzeriaProduct)
        .join(
            Product,
            col(Product.id) == col(PizzeriaProduct.product_id),
        )
        .where(
            col(PizzeriaProduct.pizzeria_id) == pizzeria_id,
            col(PizzeriaProduct.product_id).in_(product_ids),
        )
        .order_by(col(Product.id).asc())
    )

    results = session.exec(statement).all()

    return [(product, pizzeria_product) for product, pizzeria_product in results]
