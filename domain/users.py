from typing import Annotated
from enum import StrEnum

from fastapi import Depends, HTTPException, status
from sqlmodel import Session

from core.jwt.validate import ValidateToken
from infrastructure.database.session import SessionDep
from services import users as user_service


class UserRole(StrEnum):
    user = "USER"
    admin = "ADMIN"


    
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
