import grpc
import redis.asyncio as redis

from contracts.pricing.v1 import pricing_pb2, pricing_pb2_grpc
from domain.pizzeria_menu import PizzeriaMenuData
from services import pizzeria_menu as pizzeria_menu_service


class PricingService(pricing_pb2_grpc.PricingServiceServicer):
    def __init__(self, redis_client: redis.Redis, session_factory):
        self.redis_client = redis_client
        self.session_factory = session_factory

    async def CalculatePrice(self, request, context):

        with self.session_factory() as session:
            pizzeria_menu = await pizzeria_menu_service.get_all_pizzeria_menu(
                pizzeria_id=request.pizzeria_id,
                session=session,
                redis_client=self.redis_client,
            )

        menu_by_id = {product.product_id: product for product in pizzeria_menu}

        total = 0

        for product_item in request.products:
            product: PizzeriaMenuData | None = menu_by_id.get(product_item.product_id)

            if product is None:
                await context.abort(
                    grpc.StatusCode.NOT_FOUND,
                    f"Product {product_item.product_id} not found",
                )

            assert product is not None

            if not product.is_available:
                await context.abort(
                    grpc.StatusCode.FAILED_PRECONDITION,
                    f"Product {product_item.product_id} is unavailable",
                )

            if product_item.count <= 0:
                await context.abort(
                    grpc.StatusCode.INVALID_ARGUMENT,
                    "Product count must be greater than zero",
                )

            total += product.price * product_item.count

        return pricing_pb2.CalculatePriceResponse(total_price=total)
