from typing import Annotated

from fastapi import APIRouter, Depends, Path, status

from api.dependencies.permissions import ValidateUserRole
from api.schemas.products import (
    ProductCreateRequest,
    ProductResponse,
    ProductUpdateRequest,
)
from domain.users import UserRole
from infrastructure.database.models.product import Product
from infrastructure.database.session import SessionDep
from services import products as product_service

router = APIRouter(
    prefix="/products",
    tags=["Products 🥣"],
)


@router.post(
    "/create",
    status_code=status.HTTP_201_CREATED,
)
async def create_product(
    product_data: ProductCreateRequest,
    user_id: Annotated[
        int,
        Depends(ValidateUserRole(user_role=UserRole.admin)),
    ],
    session: SessionDep,
) -> ProductResponse:
    product = product_service.create_product(
        session=session,
        product=Product(**product_data.model_dump()),
    )

    return ProductResponse.model_validate(product)


@router.get("/get/all")
async def get_all_products(
    session: SessionDep,
) -> list[ProductResponse]:
    products = product_service.get_all_products(
        session=session,
    )

    return [ProductResponse.model_validate(product) for product in products]


@router.get("/get/{product_id}")
async def get_product(
    product_id: Annotated[int, Path(gt=0)],
    session: SessionDep,
) -> ProductResponse:
    product = product_service.get_product(
        session=session,
        product_id=product_id,
    )

    return ProductResponse.model_validate(product)


@router.patch("/update/{product_id}")
async def update_product(
    product_id: Annotated[int, Path(gt=0)],
    product_data: ProductUpdateRequest,
    user_id: Annotated[
        int,
        Depends(ValidateUserRole(user_role=UserRole.admin)),
    ],
    session: SessionDep,
) -> ProductResponse:
    product = product_service.update_product(
        session=session,
        product_id=product_id,
        expected_version=product_data.expected_version,
        data=product_data.model_dump(
            exclude_unset=True,
            exclude={"expected_version"},
        ),
    )

    return ProductResponse.model_validate(product)


@router.delete(
    "/delete/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_product(
    product_id: Annotated[int, Path(gt=0)],
    user_id: Annotated[
        int,
        Depends(ValidateUserRole(user_role=UserRole.admin)),
    ],
    session: SessionDep,
) -> None:
    product_service.delete_product(
        session=session,
        product_id=product_id,
    )
