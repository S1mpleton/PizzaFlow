from fastapi import HTTPException, status
from microservices.catalog.repositories import pizzeria_catalog as pizzeria_menu_repo
from redis.asyncio import Redis
from sqlmodel import Session

from domain.pagination import decode_cursor, encode_cursor
from infrastructure.redis.decorators import cached
from microservices.catalog.domain.models import CursorMenu, PizzeriaMenuData


def get_pizzeria_menu_product(
    session: Session,
    pizzeria_id: int,
    product_id: int,
) -> PizzeriaMenuData:

    pizzeria_menu_data = pizzeria_menu_repo.get_pizzeria_menu_product(
        session=session, pizzeria_id=pizzeria_id, product_id=product_id
    )

    if pizzeria_menu_data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pizzeria menu not found",
        )

    return pizzeria_menu_data


@cached(
    key_builder=lambda p: f"pizzeria:{p['pizzeria_id']}:menu",
    response_type=list[PizzeriaMenuData],
)
async def get_all_pizzeria_menu(
    session: Session,
    redis_client: Redis,
    pizzeria_id: int,
) -> list[PizzeriaMenuData]:

    return pizzeria_menu_repo.get_all_pizzeria_menu(
        session=session,
        pizzeria_id=pizzeria_id,
    )


async def get_pizzeria_menu_by_cursor(
    session: Session,
    redis_client: Redis,
    pizzeria_id: int,
    limit: int = 20,
    cursor_menu_data: str | None = None,
) -> tuple[list[PizzeriaMenuData], str | None]:

    cursor = (
        None
        if cursor_menu_data is None
        else decode_cursor(
            cursor=cursor_menu_data,
            cursor_type=CursorMenu,
        )
    )

    pizzeria_menu_full = await get_all_pizzeria_menu(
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
