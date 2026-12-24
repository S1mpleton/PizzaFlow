from pydantic import BaseModel


class ProductItem(BaseModel):
    product_id: int
    count: int


class CalculatePriceRequest(BaseModel):
    pizzeria_id: int
    product_items: list[ProductItem]


class CalculatePriceResponse(BaseModel):
    total_price: int
