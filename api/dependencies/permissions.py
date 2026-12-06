from typing import Annotated

from fastapi import Depends, HTTPException, status

from core.jwt.validate import ValidateToken
from domain.pizzeria_member import EmployeeRole
from domain.users import UserRole
from infrastructure.database.session import SessionDep
from services import users as user_service
from services import pizzeria_members as pizzeria_members_service


class ValidateUserRole:
    def __init__(
            self,
            user_role: UserRole,
    ):
        self.user_role = user_role

    async def __call__(
            self,
            user_id: Annotated[int, Depends(ValidateToken())],
            session: SessionDep
    ) -> int:
        user = user_service.get_user(
            session=session,
            user_id=user_id
        )
        if user.role != self.user_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

        return user_id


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
            pizzeria_id=1, 
        )
        return user_id