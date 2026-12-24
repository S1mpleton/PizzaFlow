from redis.asyncio import Redis
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session

from infrastructure.database.models.pizzeria_product import PizzeriaProduct

from ..db.repository import product_association as product_association_repo
from ..domain.exceptions import (
    CatalogItemAlreadyExists,
    CatalogItemNotFound,
    InvalidCatalogOperation,
)
from ..domain.models import (
    CreateProductАssociationData,
    ProductАssociationData,
    UpdateProductAssociationData,
)


async def create_product_association(
    session: Session,
    redis_client: Redis,
    pizzeria_id: int,
    product_id: int,
    create_product_association_data: CreateProductАssociationData,
) -> ProductАssociationData:
    pizzeria_product = PizzeriaProduct(
        **create_product_association_data.model_dump(),
        pizzeria_id=pizzeria_id,
        product_id=product_id,
    )
    if create_product_association_data.price < 0:
        raise InvalidCatalogOperation("Price cannot be negative")

    try:
        product_association_repo.create_product_association(session, pizzeria_product)
        session.commit()
        session.refresh(pizzeria_product)

    except IntegrityError:
        session.rollback()

        raise CatalogItemAlreadyExists(
            "Pizzeria product violates a database constraint"
        )

    except SQLAlchemyError:
        session.rollback()
        raise

    await redis_client.delete(f"pizzeria:{pizzeria_id}:menu")

    return ProductАssociationData.model_validate(pizzeria_product)


def get_product_association(
    session: Session,
    pizzeria_id: int,
    product_id: int,
) -> ProductАssociationData:

    pizzeria_product = product_association_repo.get_product_association(
        session=session, pizzeria_id=pizzeria_id, product_id=product_id
    )

    if pizzeria_product is None:
        raise CatalogItemNotFound("Pizzeria product not found")

    return ProductАssociationData.model_validate(pizzeria_product)


async def update_product_association(
    session: Session,
    redis_client: Redis,
    pizzeria_id: int,
    product_id: int,
    update_data: UpdateProductAssociationData,
) -> ProductАssociationData:

    if update_data.price is None and update_data.is_available is None:
        raise InvalidCatalogOperation("No fields to update")

    if update_data.price is not None and update_data.price < 0:
        raise InvalidCatalogOperation("Price cannot be negative")

    pizzeria_product = product_association_repo.get_product_association(
        session=session,
        pizzeria_id=pizzeria_id,
        product_id=product_id,
    )

    if pizzeria_product is None:
        raise CatalogItemNotFound("Pizzeria product not found")

    if update_data.price is not None:
        pizzeria_product.price = update_data.price

    if update_data.is_available is not None:
        pizzeria_product.is_available = update_data.is_available

    product_association_repo.update_product_association(
        session=session,
        pizzeria_product=pizzeria_product,
    )

    session.commit()

    await redis_client.delete(f"pizzeria:{pizzeria_id}:menu")

    return ProductАssociationData.model_validate(pizzeria_product)


async def delete_product_association(
    session: Session, redis_client: Redis, pizzeria_id: int, product_id: int
) -> None:
    try:
        is_deleted = product_association_repo.delete_product_association(
            session=session, pizzeria_id=pizzeria_id, product_id=product_id
        )
        session.commit()

    except SQLAlchemyError:
        session.rollback()
        raise

    if not is_deleted:
        raise CatalogItemNotFound("Pizzeria product not found")

    await redis_client.delete(f"pizzeria:{pizzeria_id}:menu")
