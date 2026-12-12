from datetime import UTC, datetime

from sqlmodel import Session, col, delete, select, update

from infrastructure.database.models.category import Category


def create_category(
    session: Session,
    name: str,
) -> Category:
    category = Category(
        name=name,
    )

    session.add(category)
    session.flush()

    return category


def get_category(
    session: Session,
    category_id: int,
) -> Category | None:
    statement = select(Category).where(col(Category.id) == category_id)

    return session.exec(statement).first()


def get_all_categories(
    session: Session,
) -> list[Category]:
    statement = select(Category)

    return list(session.exec(statement).all())


def update_category(
    session: Session,
    category_id: int,
    expected_version: int,
    data: dict,
) -> Category | None:

    stmt = (
        update(Category)
        .where(
            col(Category.id) == category_id,
            col(Category.version) == expected_version,
        )
        .values(
            **data,
            version=col(Category.version) + 1,
            updated_at=datetime.now(UTC),
        )
        .returning(Category)
    )

    return session.scalar(stmt)


def delete_category(
    session: Session,
    category_id: int,
) -> bool:
    stmt = (
        delete(Category)
        .where(col(Category.id) == category_id)
        .returning(col(Category.id))
    )

    deleted_id = session.scalar(stmt)

    return deleted_id is not None
