from pydantic import BaseModel


class ProductItemData(BaseModel):
    product_id: int
    count: int
