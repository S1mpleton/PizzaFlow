from pydantic import BaseModel, ConfigDict, Field

from domain.pizzeria_member import EmployeeRole


class PizzeriaMembershipCreateRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    role: EmployeeRole


class PizzeriaMembershipUpdateRequest(BaseModel):
    role: EmployeeRole
    expected_version: int = Field(ge=1)


class PizzeriaMembershipResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    role: EmployeeRole
    version: int
