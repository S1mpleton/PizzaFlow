from pydantic import BaseModel, Field


class GetMenuProductRequest(BaseModel):
    pizzeria_id: int
    product_id: int


class GetPizzeriaMenuResponse(BaseModel):
    product_id: int
    category_id: int

    name: str
    description: str
    image_id: int | None = None

    price: int

    is_available: bool = Field(default=False)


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
