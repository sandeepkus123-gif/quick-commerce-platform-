
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.category import Category


def get_category_by_id(db: Session, category_id: int) -> Category | None:
    """Find a category by ID."""

    statement = select(Category).where(Category.id == category_id)

    return db.scalar(statement)


def get_all_categories(db: Session) -> list[Category]:
    """Fetch all available categories."""

    statement = select(Category).order_by(Category.name)

    return list(db.scalars(statement).all())


def create_category(
    db: Session,
    name: str,
    description: str | None = None,
) -> Category:
    """Create a new product category."""

    category = Category(
        name=name,
        description=description,
    )

    db.add(category)
    db.commit()
    db.refresh(category)

    return category


def get_category_by_name(
    db: Session,
    name: str,
) -> Category | None:
    """Find a category by name."""

    statement = select(Category).where(
        Category.name.ilike(name)
    )

    return db.scalar(statement)

