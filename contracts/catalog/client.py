import grpc

from ..dependencies import _from_proto
from . import dto
from .v1 import catalog_pb2, catalog_pb2_grpc


class CatalogClient:
    def __init__(self, target: str, *, timeout: float = 2.0) -> None:
        self.channel = grpc.aio.insecure_channel(target)
        self.stub = catalog_pb2_grpc.CatalogServiceStub(self.channel)
        self.timeout = timeout

    async def get_menu_products(
        self, request: dto.GetMenuProductsRequest
    ) -> dto.GetMenuProductsResponse:
        response = await self.stub.GetMenuProducts(
            catalog_pb2.GetMenuProductsRequest(**request.model_dump()),
            timeout=self.timeout,
        )
        return _from_proto(response, dto.GetMenuProductsResponse)

    async def get_menu_product_page(
        self, request: dto.GetMenuProductPageRequest
    ) -> dto.GetMenuProductPageResponse:
        response = await self.stub.GetMenuPage(
            catalog_pb2.GetMenuPageRequest(**request.model_dump(exclude_none=True)),
            timeout=self.timeout,
        )
        return _from_proto(response, dto.GetMenuProductPageResponse)

    async def get_menu_products_by_product_ids(
        self,
        request: dto.GetMenuProductsByProductIdsRequest,
    ) -> dto.GetMenuProductsByProductIdsResponse:

        response = await self.stub.GetMenuProductsByProductIds(
            catalog_pb2.GetMenuProductsByProductIdsRequest(
                pizzeria_id=request.pizzeria_id,
                product_ids=request.product_ids,
            ),
            timeout=self.timeout,
        )

        return _from_proto(response, dto.GetMenuProductsByProductIdsResponse)

    async def add_menu_product(
        self, request: dto.AddMenuProductRequest
    ) -> dto.AddMenuProductResponse:
        response = await self.stub.AddMenuProduct(
            catalog_pb2.AddMenuProductRequest(**request.model_dump()),
            timeout=self.timeout,
        )
        return _from_proto(response, dto.AddMenuProductResponse)

    async def update_menu_product(
        self, request: dto.UpdateMenuProductRequest
    ) -> dto.UpdateMenuProductResponse:
        response = await self.stub.UpdateMenuProduct(
            catalog_pb2.UpdateMenuProductRequest(
                **request.model_dump(exclude_none=True)
            ),
            timeout=self.timeout,
        )
        return _from_proto(response, dto.UpdateMenuProductResponse)

    async def delete_menu_product(
        self, request: dto.DeleteMenuProductRequest
    ) -> dto.DeleteMenuProductResponse:
        response = await self.stub.DeleteMenuProduct(
            catalog_pb2.DeleteMenuProductRequest(**request.model_dump()),
            timeout=self.timeout,
        )
        return _from_proto(response, dto.DeleteMenuProductResponse)

    async def close_channel(self) -> None:
        await self.channel.close()
