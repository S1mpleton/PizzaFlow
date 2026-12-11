from pydantic import BaseModel, ConfigDict, Field


class CategoryCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class CategoryUpdateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    expected_version: int = Field(ge=1)


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    version: int
