from typing import Annotated

from fastapi import APIRouter, Depends, Path

from api.dependencies.permissions import UserRole, ValidateUserRole
from api.schemas.pizzeria_pricing import (
    PizzeriaCalculatePriceRequest,
    PizzeriaCalculatePriceResponse,
)
from contracts.pricing.dto import CalculatePriceRequest
from contracts.pricing.getter import PricingClientDep

router = APIRouter(
    prefix="/pricing",
    tags=["Pizzeria 🍕 / Pricing 💵"],
)


@router.post(
    "/calculate",
)
async def pizzeria_menu_calculate(
    pizzeria_id: Annotated[int, Path(..., description="The ID of the pizzeria")],
    user_id: Annotated[int, Depends(ValidateUserRole(user_role=UserRole.user))],
    pricing_client: PricingClientDep,
    calculate_data: PizzeriaCalculatePriceRequest,
) -> PizzeriaCalculatePriceResponse:
    calc_price_client = await pricing_client.calculate_price(
        CalculatePriceRequest(
            pizzeria_id=pizzeria_id,
            **calculate_data.model_dump(),
        )
    )

    return PizzeriaCalculatePriceResponse(**calc_price_client.model_dump())
