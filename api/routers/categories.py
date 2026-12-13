from typing import Annotated

from fastapi import APIRouter, Depends, Path, status

from api.dependencies.permissions import ValidateUserRole
from api.schemas.categories import (
    CategoryCreateRequest,
    CategoryResponse,
    CategoryUpdateRequest,
)
from domain.users import UserRole
from infrastructure.database.session import SessionDep
from services import categories as category_service

router = APIRouter(
    prefix="/categories",
    tags=["Categories 📋"],
)


@router.post(
    "/create",
    status_code=status.HTTP_201_CREATED,
    description="Create a new category",
)
async def create_category(
    category_data: CategoryCreateRequest,
    user_id: Annotated[
        int,
        Depends(ValidateUserRole(user_role=UserRole.admin)),
    ],
    session: SessionDep,
) -> CategoryResponse:
    category = category_service.create_category(
        session=session,
        name=category_data.name,
    )

    return CategoryResponse.model_validate(category)


@router.get(
    "/get/all",
    description="Get all categories",
)
async def get_all_categories(
    session: SessionDep,
) -> list[CategoryResponse]:
    categories = category_service.get_all_categories(
        session=session,
    )

    return [CategoryResponse.model_validate(category) for category in categories]


@router.get(
    "/get/{category_id}",
    description="Get a specific category",
)
async def get_category(
    category_id: Annotated[int, Path(gt=0, description="The ID of the category")],
    session: SessionDep,
) -> CategoryResponse:
    category = category_service.get_category(
        session=session,
        category_id=category_id,
    )

    return CategoryResponse.model_validate(category)


@router.patch(
    "/update/{category_id}",
    description="Update a category",
)
async def update_category(
    category_id: Annotated[int, Path(gt=0, description="The ID of the category")],
    category_data: CategoryUpdateRequest,
    user_id: Annotated[
        int,
        Depends(ValidateUserRole(user_role=UserRole.admin)),
    ],
    session: SessionDep,
) -> CategoryResponse:
    category = category_service.update_category(
        session=session,
        category_id=category_id,
        expected_version=category_data.expected_version,
        name=category_data.name,
    )

    return CategoryResponse.model_validate(category)


@router.delete(
    "/delete/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="Delete a category",
)
async def delete_category(
    category_id: Annotated[int, Path(gt=0, description="The ID of the category")],
    user_id: Annotated[
        int,
        Depends(ValidateUserRole(user_role=UserRole.admin)),
    ],
    session: SessionDep,
) -> None:
    category_service.delete_category(
        session=session,
        category_id=category_id,
    )
