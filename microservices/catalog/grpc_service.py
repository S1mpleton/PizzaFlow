from functools import wraps

import grpc
import redis.asyncio as redis

from contracts.catalog.v1 import catalog_pb2, catalog_pb2_grpc

from .domain.exceptions import (
    CatalogItemAlreadyExists,
    CatalogItemNotFound,
    InvalidCatalogOperation,
)
from .domain.models import CreateProductАssociationData, UpdateProductAssociationData
from .services import catalog as catalog_service
from .services import product_association as product_association_service


def grpc_error_handler(func):

    @wraps(func)
    async def wrapper(self, request, context):

        try:
            return await func(self, request, context)

        except CatalogItemNotFound as exc:
            await context.abort(
                grpc.StatusCode.NOT_FOUND,
                str(exc),
            )

        except CatalogItemAlreadyExists as exc:
            await context.abort(
                grpc.StatusCode.ALREADY_EXISTS,
                str(exc),
            )

        except InvalidCatalogOperation as exc:
            await context.abort(
                grpc.StatusCode.INVALID_ARGUMENT,
                str(exc),
            )

        except Exception:
            print("Unhandled Catalog error")
            await context.abort(
                grpc.StatusCode.INTERNAL,
                "Internal server error",
            )

    return wrapper


class CatalogService(catalog_pb2_grpc.CatalogServiceServicer):
    def __init__(self, redis_client: redis.Redis, session_factory):
        self.redis_client = redis_client
        self.session_factory = session_factory

    @grpc_error_handler
    async def GetMenuProduct(self, request, context):
        with self.session_factory() as session:
            menu_product = catalog_service.get_menu_product(
                session=session,
                pizzeria_id=request.pizzeria_id,
                product_id=request.product_id,
            )

        return catalog_pb2.GetMenuProductResponse(
            product=catalog_pb2.MenuProduct(
                **menu_product.model_dump(exclude_none=True)
            )
        )

    @grpc_error_handler
    async def GetMenuProducts(self, request, context):
        with self.session_factory() as session:
            menu_products = await catalog_service.get_menu_products(
                session=session,
                redis_client=self.redis_client,
                pizzeria_id=request.pizzeria_id,
            )

        return catalog_pb2.GetMenuProductsResponse(
            menu=[
                catalog_pb2.MenuProduct(**menu_product.model_dump(exclude_none=True))
                for menu_product in menu_products
            ]
        )

    @grpc_error_handler
    async def GetMenuProductsByProductIds(self, request, context):

        with self.session_factory() as session:
            menu_products = await catalog_service.get_catalog_items_by_product_ids(
                session=session,
                redis_client=self.redis_client,
                pizzeria_id=request.pizzeria_id,
                product_ids=list(request.product_ids),
            )

        return catalog_pb2.GetMenuProductsByProductIdsResponse(
            menu=[
                catalog_pb2.MenuProduct(**product.model_dump(exclude_none=True))
                for product in menu_products
            ]
        )

    @grpc_error_handler
    async def GetMenuPage(self, request, context):
        request_limit = request.limit if request.HasField("limit") else 20
        request_cursor = request.cursor if request.HasField("cursor") else None

        with self.session_factory() as session:
            menu_products, cursor = await catalog_service.get_menu_by_cursor(
                session=session,
                redis_client=self.redis_client,
                pizzeria_id=request.pizzeria_id,
                limit=request_limit,
                cursor_menu_data=request_cursor,
            )

        response = catalog_pb2.GetMenuPageResponse(
            menu=[
                catalog_pb2.MenuProduct(**menu_product.model_dump(exclude_none=True))
                for menu_product in menu_products
            ],
        )

        if cursor is not None:
            response.next_cursor = cursor

        return response

    @grpc_error_handler
    async def AddMenuProduct(self, request, context):
        create_product_association_data = CreateProductАssociationData(
            price=request.price,
            is_available=request.is_available,
        )

        with self.session_factory() as session:
            product_association_data = (
                await product_association_service.create_product_association(
                    session=session,
                    redis_client=self.redis_client,
                    pizzeria_id=request.pizzeria_id,
                    product_id=request.product_id,
                    create_product_association_data=create_product_association_data,
                )
            )

            menu_product_data = catalog_service.get_menu_product(
                session=session,
                pizzeria_id=product_association_data.pizzeria_id,
                product_id=product_association_data.product_id,
            )

        return catalog_pb2.AddMenuProductResponse(
            product=catalog_pb2.MenuProduct(
                **menu_product_data.model_dump(exclude_none=True)
            )
        )

    @grpc_error_handler
    async def UpdateMenuProduct(self, request, context):
        update_data = UpdateProductAssociationData(
            price=request.price if request.HasField("price") else None,
            is_available=(
                request.is_available if request.HasField("is_available") else None
            ),
        )

        with self.session_factory() as session:
            product_association_data = (
                await product_association_service.update_product_association(
                    session=session,
                    redis_client=self.redis_client,
                    pizzeria_id=request.pizzeria_id,
                    product_id=request.product_id,
                    update_data=update_data,
                )
            )

            menu_product_data = catalog_service.get_menu_product(
                session=session,
                pizzeria_id=product_association_data.pizzeria_id,
                product_id=product_association_data.product_id,
            )

        return catalog_pb2.UpdateMenuProductResponse(
            product=catalog_pb2.MenuProduct(
                **menu_product_data.model_dump(exclude_none=True)
            )
        )

    @grpc_error_handler
    async def DeleteMenuProduct(self, request, context):
        with self.session_factory() as session:
            await product_association_service.delete_product_association(
                session=session,
                redis_client=self.redis_client,
                pizzeria_id=request.pizzeria_id,
                product_id=request.product_id,
            )

        return catalog_pb2.DeleteMenuProductResponse(is_success=True)
