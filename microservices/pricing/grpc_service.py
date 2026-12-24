import logging
from functools import wraps

import grpc

from contracts.catalog.client import CatalogClient
from contracts.pricing.v1 import pricing_pb2, pricing_pb2_grpc

from .domain.exeptions import (
    InvalidPricingOperation,
    ProductNotFound,
    ProductUnavailable,
)
from .domain.models import ProductItemData
from .services import calculator as calculator_service

logger = logging.getLogger(__name__)


def grpc_error_handler(func):

    @wraps(func)
    async def wrapper(self, request, context):

        try:
            return await func(self, request, context)

        except InvalidPricingOperation as exc:
            await context.abort(
                grpc.StatusCode.INVALID_ARGUMENT,
                str(exc),
            )

        except ProductNotFound as exc:
            await context.abort(
                grpc.StatusCode.NOT_FOUND,
                str(exc),
            )

        except ProductUnavailable as exc:
            await context.abort(
                grpc.StatusCode.UNAVAILABLE,
                str(exc),
            )

        except grpc.aio.AioRpcError as exc:
            await context.abort(
                exc.code(),
                "Catalog request failed",
            )

        except Exception:
            logger.exception("Unhandled Pricing error")

            await context.abort(
                grpc.StatusCode.INTERNAL,
                "Internal server error",
            )

    return wrapper


class PricingService(pricing_pb2_grpc.PricingServiceServicer):
    def __init__(self, catalog_client: CatalogClient):
        self.catalog_client = catalog_client

    @grpc_error_handler
    async def CalculatePrice(self, request, context):

        products = [
            ProductItemData(
                product_id=item.product_id,
                count=item.count,
            )
            for item in request.product_items
        ]

        total = await calculator_service.calculate_price(
            catalog_client=self.catalog_client,
            pizzeria_id=request.pizzeria_id,
            products=products,
        )

        return pricing_pb2.CalculatePriceResponse(total_price=total)
