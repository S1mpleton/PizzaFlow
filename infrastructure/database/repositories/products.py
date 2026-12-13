from datetime import UTC, datetime

from sqlmodel import Session, col, delete, select, update

from infrastructure.database.models.product import Product


def create_product(
    session: Session,
    product: Product,
) -> Product:
    session.add(product)
    session.flush()

    return product


def get_product(
    session: Session,
    product_id: int,
) -> Product | None:
    statement = select(Product).where(col(Product.id) == product_id)

    return session.exec(statement).first()


def get_all_products(
    session: Session,
) -> list[Product]:
    statement = select(Product)

    return list(session.exec(statement).all())


def update_product(
    session: Session,
    product_id: int,
    expected_version: int,
    data: dict,
) -> Product | None:

    stmt = (
        update(Product)
        .where(
            col(Product.id) == product_id,
            col(Product.version) == expected_version,
        )
        .values(
            **data,
            version=col(Product.version) + 1,
            updated_at=datetime.now(UTC),
        )
        .returning(Product)
    )

    return session.scalar(stmt)


def delete_product(
    session: Session,
    product_id: int,
) -> bool:
    stmt = (
        delete(Product).where(col(Product.id) == product_id).returning(col(Product.id))
    )

    deleted_id = session.scalar(stmt)

    return deleted_id is not None
