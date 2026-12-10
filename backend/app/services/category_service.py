
from sqlalchemy.orm import Session

from app.models.category import Category
from app.repositories.category_repository import (
    create_category,
    get_category_by_name,
)


def add_category(
    db: Session,
    name: str,
    description: str | None = None,
) -> Category:
    """Create a category if its name does not already exist."""

    existing_category = get_category_by_name(db, name)

    if existing_category:
        raise ValueError("Category already exists")

    return create_category(
        db=db,
        name=name,
        description=description,
    )


def update_category(
    db: Session,
    category_id: int,
    name: str,
    description: str | None = None,
) -> Category:
    """Update an existing category."""

    category = db.get(Category, category_id)

    if not category:
        raise ValueError("Category not found")

    existing_category = get_category_by_name(db, name)

    if existing_category and existing_category.id != category_id:
        raise ValueError("Category name already exists")

    category.name = name
    category.description = description

    db.commit()
    db.refresh(category)

    return category



def delete_category(
    db: Session,
    category_id: int,
) -> None:
    """Delete an existing category."""

    category = db.get(Category, category_id)

    if not category:
        raise ValueError("Category not found")

    db.delete(category)
    db.commit()
