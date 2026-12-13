from datetime import UTC, datetime

from sqlmodel import Field, SQLModel


class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)

    category_id: int = Field(foreign_key="category.id")
    name: str = Field(index=True)
    description: str = Field(...)

    image_id: int | None = Field(default=None)

    version: int = Field(default=1)

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
