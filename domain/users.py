from enum import StrEnum

from pydantic import BaseModel, EmailStr, Field


class CreateUserData(BaseModel):
    nickname: str = Field(default="Guest")
    email: EmailStr = Field(...)
    password: str = Field(...)


class UserRole(StrEnum):
    user = "USER"
    admin = "ADMIN"
