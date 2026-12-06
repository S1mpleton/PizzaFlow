from enum import StrEnum
from typing import Annotated

from fastapi import Depends
from pydantic import BaseModel

from core.jwt.validate import ValidateToken

from infrastructure.database.session import SessionDep
from services import pizzeria_members as pizzeria_members_service



class CreatePizzeriaMemberData(BaseModel):
    user_id: int
    pizzeria_id: int
    role: EmployeeRole

class UpdatePizzeriaMemberData(BaseModel):
    role: EmployeeRole




class EmployeeRole(StrEnum):
    manager = "MANAGER"
    kitchen_staff = "KITCHEN_STAFF"
    courier = "COURIER"



class ValidateUserPermissions:
    def __init__(
            self,
            employee_role: EmployeeRole,
    ):
        self.employee_role = employee_role

    async def __call__(
            self,
            user_id: Annotated[int, Depends(ValidateToken())],
            session: SessionDep
    ) -> int:
        pizzeria_members_service.get_pizzeria_member(
            session=session,
            user_id=user_id,
            pizzeria_id=1,  # Replace with the actual pizzeria ID you want to validate against
        )
        return user_id
