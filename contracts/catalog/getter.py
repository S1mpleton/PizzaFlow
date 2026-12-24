from typing import Annotated

from fastapi import Depends, Request

from .client import CatalogClient


def get_catalog_client(request: Request) -> CatalogClient:
    return request.app.state.catalog_client


CatalogClientDep = Annotated[
    CatalogClient,
    Depends(get_catalog_client),
]
