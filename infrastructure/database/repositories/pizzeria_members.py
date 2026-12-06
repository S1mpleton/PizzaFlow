
from sqlmodel import Session, select, update, col, delete

from domain.pizzeria_member import EmployeeRole
from infrastructure.database.models.pizzeria_member import PizzeriaMember


def create_pizzeria_member(
    session: Session,
    user_id: int,
    pizzeria_id: int,
    role: EmployeeRole,
) -> PizzeriaMember:

    member = PizzeriaMember(
        user_id=user_id,
        pizzeria_id=pizzeria_id,
        role=role,
    )

    session.add(member)
    session.flush()

    return member


def get_pizzeria_memberships(
    session: Session,
    user_id: int,
) -> list[PizzeriaMember]:

    statement = select(PizzeriaMember).where(
        col(PizzeriaMember.user_id) == user_id
    )

    return list(session.exec(statement).all())


def get_pizzeria_member(
    session: Session,
    user_id: int,
    pizzeria_id: int,
) -> PizzeriaMember | None:

    statement = select(PizzeriaMember).where(
        col(PizzeriaMember.user_id) == user_id,
        col(PizzeriaMember.pizzeria_id) == pizzeria_id,
    )

    return session.exec(statement).first()


def update_pizzeria_member(
    session: Session,
    pizzeria_id: int,
    user_id: int,
    expected_version: int,
    role: EmployeeRole,
) -> PizzeriaMember | None:

    stmt = (
        update(PizzeriaMember)
        .where(
            col(PizzeriaMember.pizzeria_id) == pizzeria_id,
            col(PizzeriaMember.user_id) == user_id,
            col(PizzeriaMember.version) == expected_version,
        )
        .values(
            role=role,
            version=col(PizzeriaMember.version) + 1,
        )
        .returning(PizzeriaMember)
    )

    return session.scalar(stmt)

def delete_pizzeria_member(
    session: Session,
    pizzeria_id: int,
    user_id: int,
) -> bool:

    stmt = (
        delete(PizzeriaMember)
        .where(
            col(PizzeriaMember.pizzeria_id) == pizzeria_id,
            col(PizzeriaMember.user_id) == user_id,
        )
        .returning(col(PizzeriaMember.id))
    )

    return session.scalar(stmt) is not None
