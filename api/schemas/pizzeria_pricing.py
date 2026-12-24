from pydantic import BaseModel


class PizzeriaMenuProductItemRequest(BaseModel):
    product_id: int
    count: int


class PizzeriaCalculatePriceRequest(BaseModel):
    product_items: list[PizzeriaMenuProductItemRequest]


class PizzeriaCalculatePriceResponse(BaseModel):
    total_price: int
