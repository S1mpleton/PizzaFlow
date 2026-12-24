from typing import Annotated

from fastapi import Depends, Request

from .client import PricingClient


def get_pricing_client(request: Request) -> PricingClient:
    return request.app.state.pricing_client


PricingClientDep = Annotated[
    PricingClient,
    Depends(get_pricing_client),
]
