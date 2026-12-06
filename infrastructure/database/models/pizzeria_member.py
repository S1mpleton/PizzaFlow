from sqlmodel import SQLModel, Field, UniqueConstraint

from domain.pizzeria_member import EmployeeRole


class PizzeriaMember(SQLModel, table=True):
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "pizzeria_id",
            name="uq_pizzeria_member",
        ),
    )
        
    id: int | None = Field(default=None, primary_key=True)

    user_id: int = Field(foreign_key="user.id")
    pizzeria_id: int = Field(foreign_key="pizzeria.id")

    role: EmployeeRole
    version: int = Field(default=1)