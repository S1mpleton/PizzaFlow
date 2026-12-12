from pydantic import BaseModel, ConfigDict, Field


class PizzeriaProductCreateRequest(BaseModel):
    pizzeria_id: int
    product_id: int

    price: int
    is_available: bool = Field(default=False)


class PizzeriaProductUpdateRequest(BaseModel):
    pizzeria_id: int
    product_id: int | None = None

    price: int | None = None
    is_available: bool | None = Field(default=None)


class PizzeriaProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int

    pizzeria_id: int
    product_id: int

    price: int
    is_available: bool = Field(default=False)


class PizzeriaProductPageResponse(BaseModel):
    products: list[PizzeriaProductResponse]
    next_cursor: str | None = None
