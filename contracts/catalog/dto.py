from pydantic import BaseModel, Field


class MenuProduct(BaseModel):
    product_id: int
    category_id: int
    image_id: int | None = None
    name: str
    description: str
    price: int
    is_available: bool


# Request
class GetMenuProductRequest(BaseModel):
    pizzeria_id: int
    product_id: int


class GetMenuProductsRequest(BaseModel):
    pizzeria_id: int


class GetMenuProductPageRequest(BaseModel):
    pizzeria_id: int
    limit: int = Field(default=20, ge=1, le=100)
    cursor: str | None = None


class GetMenuProductsByProductIdsRequest(BaseModel):
    pizzeria_id: int
    product_ids: list[int]


class AddMenuProductRequest(BaseModel):
    pizzeria_id: int
    product_id: int
    price: int
    is_available: bool


class UpdateMenuProductRequest(BaseModel):
    pizzeria_id: int
    product_id: int
    price: int | None = None
    is_available: bool | None = None


class DeleteMenuProductRequest(BaseModel):
    pizzeria_id: int
    product_id: int


# Response
class GetMenuProductResponse(BaseModel):
    product: MenuProduct


class GetMenuProductsResponse(BaseModel):
    menu: list[MenuProduct]


class GetMenuProductsByProductIdsResponse(BaseModel):
    menu: list[MenuProduct]


class AddMenuProductResponse(BaseModel):
    product: MenuProduct


class UpdateMenuProductResponse(BaseModel):
    product: MenuProduct


class GetMenuProductPageResponse(BaseModel):
    menu: list[MenuProduct]
    next_cursor: str | None = None


class DeleteMenuProductResponse(BaseModel):
    is_success: bool
