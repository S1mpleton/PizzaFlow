from pydantic import BaseModel, Field


class PizzeriaProductCreateData(BaseModel):
    pizzeria_id: int
    product_id: int

    price: int
    is_available: bool = Field(default=False)
