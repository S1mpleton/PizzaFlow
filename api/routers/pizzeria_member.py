from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from api.dependencies.permissions import RequirePizzeriaRole
from api.schemas.pizzerias_member import (
    PizzeriaMembershipCreateRequest,
    PizzeriaMembershipResponse,
    PizzeriaMembershipUpdateRequest,
)
from domain.pizzeria_member import (
    CreatePizzeriaMemberData,
    EmployeeRole,
    UpdatePizzeriaMemberData,
)
from infrastructure.database.session import SessionDep
from services import pizzeria_members as pizzeria_members_service

router = APIRouter(
    prefix="/members",
    tags=["Pizzeria 🍕 / Members 🧑‍🍳"],
)


@router.post(
    "/create",
)
async def create_membership(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    pizzeria_membership_data: PizzeriaMembershipCreateRequest,
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
) -> PizzeriaMembershipResponse:
    pizzeria_membership = pizzeria_members_service.create_pizzeria_member(
        session,
        CreatePizzeriaMemberData(
            **pizzeria_membership_data.model_dump(), pizzeria_id=pizzeria_id
        ),
    )

    return PizzeriaMembershipResponse.model_validate(pizzeria_membership)


@router.get(
    "/get",
    description="Get a specific pizzeria membership",
)
async def get_membership(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    member_user_id: Annotated[int, Query(..., description="The ID of the member")],
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
) -> PizzeriaMembershipResponse:

    membership = pizzeria_members_service.get_pizzeria_member(
        session=session,
        user_id=member_user_id,
        pizzeria_id=pizzeria_id,
    )

    return PizzeriaMembershipResponse.model_validate(membership)


@router.patch(
    "/update",
    description="Update a pizzeria membership",
)
async def update_membership(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    member_user_id: Annotated[int, Query(..., description="The ID of the member")],
    membership_data: PizzeriaMembershipUpdateRequest,
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
) -> PizzeriaMembershipResponse:

    membership = pizzeria_members_service.update_pizzeria_member(
        session=session,
        pizzeria_id=pizzeria_id,
        user_id=member_user_id,
        expected_version=membership_data.expected_version,
        data=UpdatePizzeriaMemberData(
            role=membership_data.role,
        ),
    )

    return PizzeriaMembershipResponse.model_validate(membership)


@router.delete(
    "/delete",
    description="Delete a pizzeria membership",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_membership(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    member_user_id: Annotated[int, Query(..., description="The ID of the member")],
    user_id: Annotated[
        int, Depends(RequirePizzeriaRole(allowed_roles={EmployeeRole.manager}))
    ],
    session: SessionDep,
) -> None:

    pizzeria_members_service.delete_pizzeria_member(
        session=session,
        pizzeria_id=pizzeria_id,
        user_id=member_user_id,
    )
