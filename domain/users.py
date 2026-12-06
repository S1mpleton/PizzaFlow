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

