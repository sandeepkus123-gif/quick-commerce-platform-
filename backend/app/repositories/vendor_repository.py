
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.vendor import Vendor


def get_vendor_by_id(db: Session, vendor_id: int) -> Vendor | None:
    """Find a vendor by ID."""

    statement = select(Vendor).where(Vendor.id == vendor_id)

    return db.scalar(statement)


def get_vendor_by_user_id(db: Session, user_id: int) -> Vendor | None:
    """Find vendor profile associated with a user."""

    statement = select(Vendor).where(Vendor.user_id == user_id)

    return db.scalar(statement)


def create_vendor(
    db: Session,
    user_id: int,
    store_name: str,
    description: str | None = None,
) -> Vendor:
    """Create a vendor profile with pending approval status."""

    vendor = Vendor(
        user_id=user_id,
        store_name=store_name,
        description=description,
    )

    db.add(vendor)
    db.commit()
    db.refresh(vendor)

    return vendor


def get_all_vendors(db: Session) -> list[Vendor]:
    """Fetch all registered vendors."""

    statement = select(Vendor).order_by(Vendor.created_at.desc())

    return list(db.scalars(statement).all())
