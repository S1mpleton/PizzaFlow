from pydantic import BaseModel, ConfigDict, Field


class CreateProductАssociationData(BaseModel):
    price: int = Field(ge=0)
    is_available: bool


class UpdateProductAssociationData(BaseModel):
    price: int | None = Field(ge=0, default=None)
    is_available: bool | None = None


class ProductАssociationData(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int

    pizzeria_id: int
    product_id: int

    price: int
    is_available: bool


class MenuProductData(BaseModel):
    product_id: int
    category_id: int

    name: str
    description: str
    image_id: int | None

    price: int
    is_available: bool


class CursorMenu(BaseModel):
    product_id: int = Field(ge=1, strict=True)
