from redis.asyncio import Redis
from sqlmodel import Session

from domain.pagination import decode_cursor, encode_cursor
from infrastructure.redis.decorators import cached

from ..db.repository import catalog
from ..domain.exceptions import CatalogItemNotFound
from ..domain.models import CursorMenu, MenuProductData


def get_menu_product(
    session: Session, pizzeria_id: int, product_id: int
) -> MenuProductData:
    menu_product_data = catalog.get_catalog_item(
        session=session, pizzeria_id=pizzeria_id, product_id=product_id
    )

    if menu_product_data is None:
        raise CatalogItemNotFound("Catalog item not found")

    product, pizzeria_product = menu_product_data

    return MenuProductData(
        product_id=pizzeria_product.product_id,
        category_id=product.category_id,
        name=product.name,
        description=product.description,
        image_id=product.image_id,
        price=pizzeria_product.price,
        is_available=pizzeria_product.is_available,
    )


@cached(
    key_builder=lambda p: f"pizzeria:{p['pizzeria_id']}:menu",
    response_type=list[MenuProductData],
)
async def get_menu_products(
    session: Session,
    redis_client: Redis,
    pizzeria_id: int,
) -> list[MenuProductData]:
    menu_product_data = catalog.get_catalog_items(
        session=session, pizzeria_id=pizzeria_id
    )

    return [
        MenuProductData(
            product_id=pizzeria_product.product_id,
            category_id=product.category_id,
            name=product.name,
            description=product.description,
            image_id=product.image_id,
            price=pizzeria_product.price,
            is_available=pizzeria_product.is_available,
        )
        for product, pizzeria_product in menu_product_data
    ]


async def get_catalog_items_by_product_ids(
    session: Session,
    redis_client: Redis,
    pizzeria_id: int,
    product_ids: list[int],
) -> list[MenuProductData]:

    if not product_ids:
        return []

    menu_products = await get_menu_products(
        session=session,
        redis_client=redis_client,
        pizzeria_id=pizzeria_id,
    )

    product_ids_set = set(product_ids)

    return [
        product for product in menu_products if product.product_id in product_ids_set
    ]


async def get_menu_by_cursor(
    session: Session,
    redis_client: Redis,
    pizzeria_id: int,
    limit: int = 20,
    cursor_menu_data: str | None = None,
) -> tuple[list[MenuProductData], str | None]:

    cursor = (
        None
        if cursor_menu_data is None
        else decode_cursor(
            cursor=cursor_menu_data,
            cursor_type=CursorMenu,
        )
    )

    pizzeria_menu_full = await get_menu_products(
        session=session,
        redis_client=redis_client,
        pizzeria_id=pizzeria_id,
    )

    start_product_id = 0 if cursor is None else cursor.product_id

    filtered_menu = [
        product
        for product in pizzeria_menu_full
        if product.product_id > start_product_id
    ]

    page = filtered_menu[: limit + 1]

    has_next = len(page) > limit

    page = page[:limit]

    next_cursor = None

    if has_next:
        next_cursor = encode_cursor(CursorMenu(product_id=page[-1].product_id))

    return page, next_cursor
