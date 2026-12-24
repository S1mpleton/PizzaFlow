from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from api.dependencies.permissions import RequirePizzeriaRole
from api.schemas.pizzeria_menu import (
    PizzeriaMenuAddProductRequest,
    PizzeriaMenuPageResponse,
    PizzeriaMenuResponse,
    PizzeriaMenuUpdateProductRequest,
)
from contracts.catalog import dto
from contracts.catalog.getter import CatalogClientDep
from domain.pizzeria_member import EmployeeRole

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
    catalog_client: CatalogClientDep,
    product_menu_data: PizzeriaMenuAddProductRequest,
) -> PizzeriaMenuResponse:

    add_menu_product_response = await catalog_client.add_menu_product(
        dto.AddMenuProductRequest(
            pizzeria_id=pizzeria_id,
            product_id=product_id,
            price=product_menu_data.price,
            is_available=product_menu_data.is_available,
        )
    )

    return PizzeriaMenuResponse(**add_menu_product_response.product.model_dump())


@router.get("/get/page/cursor")
async def pizzeria_menu_get_page_by_corsor(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    catalog_client: CatalogClientDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: str | None = None,
) -> PizzeriaMenuPageResponse:

    get_menu_product_response = await catalog_client.get_menu_product_page(
        dto.GetMenuProductPageRequest(
            pizzeria_id=pizzeria_id, limit=limit, cursor=cursor
        )
    )

    return PizzeriaMenuPageResponse(
        menu=[
            PizzeriaMenuResponse(**menu_product.model_dump())
            for menu_product in get_menu_product_response.menu
        ],
        next_cursor=get_menu_product_response.next_cursor,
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
    catalog_client: CatalogClientDep,
    update_menu_product: PizzeriaMenuUpdateProductRequest,
) -> PizzeriaMenuResponse:

    update_menu_product_response = await catalog_client.update_menu_product(
        dto.UpdateMenuProductRequest(
            pizzeria_id=pizzeria_id,
            product_id=product_id,
            price=update_menu_product.price,
            is_available=update_menu_product.is_available,
        )
    )

    return PizzeriaMenuResponse(**update_menu_product_response.product.model_dump())


@router.delete(
    "/delete/{product_id}",
)
async def pizzeria_menu_delete_product(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    product_id: Annotated[int, Path(..., description="The ID of the product")],
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    catalog_client: CatalogClientDep,
) -> None:

    await catalog_client.delete_menu_product(
        dto.DeleteMenuProductRequest(
            pizzeria_id=pizzeria_id,
            product_id=product_id,
        )
    )
