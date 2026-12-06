from datetime import datetime, timezone

from sqlmodel import Session, select, update, col, delete

from infrastructure.database.models.pizzeria import Pizzeria


def create_pizzeria(
        session: Session,
        name: str,
        address: str,
) -> Pizzeria:
    pizzeria = Pizzeria(
        name=name,
        address=address,
    )

    session.add(pizzeria)
    session.flush()

    return pizzeria


def get_pizzeria(
        session: Session,
        pizzeria_id: int,
) -> Pizzeria | None:
    statement = select(Pizzeria).where(
        col(Pizzeria.id) == pizzeria_id
    )

    return session.exec(statement).first()


def get_all_pizzerias(
        session: Session,
) -> list[Pizzeria]:
    statement = select(Pizzeria)

    return list(session.exec(statement).all())


def update_pizzeria(
    session: Session,
    pizzeria_id: int,
    expected_version: int,
    data: dict,
) -> Pizzeria | None:

    stmt = (
        update(Pizzeria)
        .where(
            col(Pizzeria.id) == pizzeria_id,
            col(Pizzeria.version) == expected_version,
        )
        .values(
            **data,
            version=col(Pizzeria.version) + 1,
            updated_at=datetime.now(timezone.utc),
        )
        .returning(Pizzeria)
    )

    return session.scalar(stmt)


def delete_pizzeria(
    session: Session,
    pizzeria_id: int,
) -> bool:
    stmt = (
        delete(Pizzeria)
        .where(col(Pizzeria.id) == pizzeria_id)
        .returning(col(Pizzeria.id))
    )

    deleted_id = session.scalar(stmt)

    return deleted_id is not None




