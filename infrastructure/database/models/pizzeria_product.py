from sqlmodel import Field, SQLModel, UniqueConstraint


class PizzeriaProduct(SQLModel, table=True):
    __table_args__ = (
        UniqueConstraint(
            "product_id",
            "pizzeria_id",
            name="uq_pizzeria_product",
        ),
    )

    id: int | None = Field(default=None, primary_key=True)

    pizzeria_id: int = Field(foreign_key="pizzeria.id")
    product_id: int = Field(foreign_key="product.id")

    price: int

    is_available: bool = Field(default=False)
