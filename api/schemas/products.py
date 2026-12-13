from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductCreateRequest(BaseModel):
    category_id: int = Field(gt=0)
    name: str = Field(min_length=1)
    description: str
    image_id: int | None = None


class ProductUpdateRequest(BaseModel):
    category_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=1)
    description: str | None = None
    image_id: int | None = None

    expected_version: int = Field(ge=1)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category_id: int
    name: str
    description: str
    image_id: int | None = None

    version: int

    created_at: datetime
    updated_at: datetime
