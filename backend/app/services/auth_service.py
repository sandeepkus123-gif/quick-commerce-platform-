
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User
from app.repositories.user_repository import (
    create_user,
    get_user_by_email,
)


def register_user(db: Session, user_data) -> User:
    """Register a new customer account."""

    existing_user = get_user_by_email(db, user_data.email)

    if existing_user:
        raise ValueError("Email is already registered")

    hashed_password = hash_password(user_data.password)

    return create_user(
        db=db,
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hashed_password,
    )


def login_user(db: Session, email: str, password: str) -> dict:
    """Authenticate a user and generate an access token."""

    user = get_user_by_email(db, email)

    if not user or not verify_password(password, user.hashed_password):
        raise ValueError("Invalid email or password")

    if not user.is_active:
        raise ValueError("User account is inactive")

    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role.value,
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }
