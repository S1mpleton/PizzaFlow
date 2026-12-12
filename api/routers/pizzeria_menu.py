from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from pydantic import TypeAdapter

from api.dependencies.permissions import RequirePizzeriaRole
from api.schemas.pizzeria_menu import (
    PizzeriaMenuAddProductRequest,
    PizzeriaMenuPageResponse,
    PizzeriaMenuResponse,
    PizzeriaMenuUpdateProductRequest,
)
from domain.pizzeria_member import EmployeeRole
from domain.pizzeria_menu import PizzeriaMenuData
from domain.pizzeria_products import PizzeriaProductCreateData
from infrastructure.database.session import SessionDep
from infrastructure.redis.getter import RedisClientDep
from services import pizzeria_menu as pizzeria_menu_service
from services import pizzeria_products as pizzeria_product_service

menu_adapter = TypeAdapter(list[PizzeriaMenuData])

router = APIRouter(
    prefix="/menu",
    tags=["Pizzeria 🍕 / Menu 🍽️"],
)


@router.post(
    "/add/{product_id}",
)
async def pizzeria_menu_add(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    product_id: Annotated[int, Path(..., description="The ID of the product")],
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
    product_menu_data: PizzeriaMenuAddProductRequest,
) -> PizzeriaMenuResponse:

    pizzeria_product_service.create_pizzeria_product(
        session=session,
        pizzeria_product_data=PizzeriaProductCreateData(
            **product_menu_data.model_dump(),
            pizzeria_id=pizzeria_id,
            product_id=product_id,
        ),
    )

    pizzeria_menu_data = pizzeria_menu_service.get_pizzeria_menu_product(
        session=session, pizzeria_id=pizzeria_id, product_id=product_id
    )

    return PizzeriaMenuResponse(**pizzeria_menu_data.model_dump())


@router.get("/get/page/cursor")
async def pizzeria_menu_get_page_by_corsor(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
    redis_client: RedisClientDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor_menu_data: str | None = None,
) -> PizzeriaMenuPageResponse:

    (
        pizzeria_menu_page,
        cursor_menu,
    ) = await pizzeria_menu_service.get_pizzeria_menu_by_cursor(
        session=session,
        redis_client=redis_client,
        pizzeria_id=pizzeria_id,
        limit=limit,
        cursor_menu_data=cursor_menu_data,
    )

    return PizzeriaMenuPageResponse(
        menu=[
            PizzeriaMenuResponse(**menu_data.model_dump())
            for menu_data in pizzeria_menu_page
        ],
        next_cursor=cursor_menu,
    )


@router.patch(
    "/update/{product_id}",
)
async def pizzeria_menu_update_product(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    product_id: Annotated[int, Path(..., description="The ID of the product")],
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
    update_menu_product: PizzeriaMenuUpdateProductRequest,
) -> PizzeriaMenuResponse:
    pizzeria_product_service.create_pizzeria_product(
        session=session,
        pizzeria_product_data=PizzeriaProductCreateData(
            **update_menu_product.model_dump(),
            pizzeria_id=pizzeria_id,
            product_id=product_id,
        ),
    )

    pizzeria_menu_data = pizzeria_menu_service.get_pizzeria_menu_product(
        session=session, pizzeria_id=pizzeria_id, product_id=product_id
    )

    return PizzeriaMenuResponse(**pizzeria_menu_data.model_dump())


@router.delete(
    "/delete/{product_id}",
)
async def pizzeria_menu_delete_product(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    product_id: Annotated[int, Path(..., description="The ID of the product")],
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
) -> None:

    pizzeria_product_service.delete_pizzeria_product(
        session=session, pizzeria_id=pizzeria_id, product_id=product_id
    )
