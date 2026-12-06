from datetime import datetime

from pydantic import BaseModel


class CreatePizzeriaRequest(BaseModel):
    name: str
    address: str


class UpdatePizzeriaRequest(BaseModel):
    name: str | None = None
    address: str | None = None
    expected_version: int


class PizzeriaResponse(BaseModel):
    id: int
    name: str
    address: str
    version: int

    created_at: datetime
    updated_at: datetime