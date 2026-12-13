from pydantic import BaseModel, Field


class PizzeriaMenuData(BaseModel):
    product_id: int
    category_id: int

    name: str
    description: str
    image_id: int | None

    price: int
    is_available: bool


class CursorMenu(BaseModel):
    product_id: int = Field(ge=1, strict=True)
