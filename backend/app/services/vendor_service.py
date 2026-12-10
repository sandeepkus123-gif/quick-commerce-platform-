
from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.user import User
from app.models.vendor import Vendor
from app.repositories.vendor_repository import (
    create_vendor,
    get_vendor_by_user_id,
)


def register_vendor(
    db: Session,
    current_user: User,
    vendor_data,
) -> Vendor:
    """Register a user as a vendor."""

    existing_vendor = get_vendor_by_user_id(
        db,
        current_user.id,
    )

    if existing_vendor:
        raise ValueError("Vendor account already exists")

    current_user.role = UserRole.VENDOR

    return create_vendor(
        db=db,
        user_id=current_user.id,
        store_name=vendor_data.store_name,
        description=vendor_data.description,
    )
