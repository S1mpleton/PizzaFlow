from typing import Annotated

from fastapi import Depends, APIRouter

from api.schemas.pizzerias import CreatePizzeriaRequest, PizzeriaResponse
from api.schemas.pizzerias_member import PizzeriaMembershipResponse
from core.jwt.validate import ValidateToken
from domain.pizzerias import CreatePizzeriaData
from domain.users import UserRole
from infrastructure.database.session import SessionDep
from services import pizzerias as pizzeria_service
from services import pizzeria_members as pizzeria_members_service
from api.dependencies.permissions import ValidateUserRole


router = APIRouter(
    prefix="/pizzerias",
    tags=["Pizzerias 🍕"],
)


@router.post(
    "/create",
    description="Create a new pizzeria"
)
async def create_pizzeria(
        create_pizzeria_request: CreatePizzeriaRequest,
        user_id: Annotated[int, Depends(ValidateUserRole(user_role=UserRole.admin))],
        session: SessionDep
) -> PizzeriaResponse:
    
    pizzeria = pizzeria_service.create_pizzeria(
        session=session,
        create_pizzeria_data=CreatePizzeriaData.model_validate(
            create_pizzeria_request.model_dump()
        ),
    )

    return PizzeriaResponse.model_validate(pizzeria)


@router.get(
    "/get/all",
    description="Get all pizzerias"
)
async def get_all_pizzerias(
        user_id: Annotated[int, Depends(ValidateUserRole(user_role=UserRole.admin))],
        session: SessionDep
) -> list[PizzeriaResponse]:
    
    pizzerias = pizzeria_service.get_all_pizzerias(
        session=session
    )

    return [PizzeriaResponse.model_validate(pizzeria) for pizzeria in pizzerias]


@router.get(
    "/get/memberships",
    description="Get memberships pizzerias"
)
async def get_pizzeria_memberships(
        user_id: Annotated[int, Depends(ValidateToken())],
        session: SessionDep
) -> list[PizzeriaMembershipResponse]:
    
    pizzerias = pizzeria_members_service.get_pizzeria_memberships(
        user_id=user_id,
        session=session
    )

    return [PizzeriaMembershipResponse.model_validate(pizzeria) for pizzeria in pizzerias]


    
    
    

    