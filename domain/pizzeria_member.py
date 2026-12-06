from enum import StrEnum

from pydantic import BaseModel



class EmployeeRole(StrEnum):
    manager = "MANAGER"
    kitchen_staff = "KITCHEN_STAFF"
    courier = "COURIER"


class CreatePizzeriaMemberData(BaseModel):
    user_id: int
    pizzeria_id: int
    role: EmployeeRole

class UpdatePizzeriaMemberData(BaseModel):
    role: EmployeeRole


