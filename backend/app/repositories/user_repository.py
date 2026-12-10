
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


def get_user_by_email(db: Session, email: str) -> User | None:
    """Find a user by email address."""

    statement = select(User).where(User.email == email)

    return db.scalar(statement)


def get_user_by_id(db: Session, user_id: int) -> User | None:
    """Find a user by database ID."""

    statement = select(User).where(User.id == user_id)

    return db.scalar(statement)


def create_user(
    db: Session,
    full_name: str,
    email: str,
    hashed_password: str,
) -> User:
    """Create and save a new customer account."""

    user = User(
        full_name=full_name,
        email=email,
        hashed_password=hashed_password,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user
