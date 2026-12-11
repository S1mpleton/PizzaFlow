from sqlmodel import Session, col, select

from domain.pizzeria_menu import PizzeriaMenuData
from infrastructure.database.models.pizzeria_product import PizzeriaProduct
from infrastructure.database.models.product import Product


def get_pizzeria_menu_product(
    session: Session,
    pizzeria_id: int,
    product_id: int,
) -> PizzeriaMenuData | None:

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

    return PizzeriaMenuData(
        product_id=menu_product.product_id,
        category_id=product.category_id,
        name=product.name,
        description=product.description,
        image_id=product.image_id,
        price=menu_product.price,
        is_available=menu_product.is_available,
    )


def get_all_pizzeria_menu(
    session: Session,
    pizzeria_id: int,
) -> list[PizzeriaMenuData]:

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

    return [
        PizzeriaMenuData(
            product_id=menu_product.product_id,
            category_id=product.category_id,
            name=product.name,
            description=product.description,
            image_id=product.image_id,
            price=menu_product.price,
            is_available=menu_product.is_available,
        )
        for product, menu_product in results
    ]
