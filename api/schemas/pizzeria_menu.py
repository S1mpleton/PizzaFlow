from pydantic import BaseModel, Field


class PizzeriaMenuAddProductRequest(BaseModel):
    price: int
    is_available: bool


class PizzeriaMenuUpdateProductRequest(BaseModel):
    price: int | None = None
    is_available: bool | None = None


class PizzeriaMenuResponse(BaseModel):
    product_id: int
    category_id: int

    name: str
    description: str
    image_id: int | None = None

    price: int

    is_available: bool = Field(default=False)


class PizzeriaMenuPageResponse(BaseModel):
    menu: list[PizzeriaMenuResponse]
    next_cursor: str | None = None


class PizzeriaMenuProductItemRequest(BaseModel):
    product_id: int
    count: int


class PizzeriaMenuCalculatePriceRequest(BaseModel):
    products: list[PizzeriaMenuProductItemRequest]


class PizzeriaMenuCalculatePriceResponse(BaseModel):
    total_price: int
