import grpc

from ..dependencies import _from_proto
from . import dto
from .v1 import pricing_pb2, pricing_pb2_grpc


class PricingClient:
    def __init__(self, target: str, *, timeout: float = 2.0) -> None:
        self.channel = grpc.aio.insecure_channel(target)
        self.stub = pricing_pb2_grpc.PricingServiceStub(self.channel)
        self.timeout = timeout

    async def calculate_price(
        self, request: dto.CalculatePriceRequest
    ) -> dto.CalculatePriceResponse:
        response = await self.stub.CalculatePrice(
            pricing_pb2.CalculatePriceRequest(**request.model_dump()),
            timeout=self.timeout,
        )
        return _from_proto(response, dto.CalculatePriceResponse)

    async def close_channel(self) -> None:
        await self.channel.close()
