from sqlalchemy.orm import Session

from app.models.enums import VendorStatus
from app.models.vendor import Vendor
from app.repositories.vendor_repository import get_vendor_by_id
from app.repositories.product_repository import get_all_products
from app.repositories.product_repository import get_product_by_id
from sqlalchemy import select
from app.models.order import Order
from app.models.vendor import Vendor
from app.repositories.vendor_repository import get_all_vendors

def update_vendor_status(
    db: Session,
    vendor_id: int,
    status: VendorStatus,
) -> Vendor:
    """Approve or reject a vendor registration."""

    vendor = get_vendor_by_id(db, vendor_id)

    if not vendor:
        raise ValueError("Vendor not found")

    vendor.status = status

    db.commit()
    db.refresh(vendor)

    return vendor


def get_all_platform_products(db: Session):
    """Return all products for admin management."""

    return get_all_products(db, include_inactive=True)



def update_product_status(
    db: Session,
    product_id: int,
    is_active: bool,
):
    """Activate or deactivate a product."""

    product = get_product_by_id(db, product_id)

    if not product:
        raise ValueError("Product not found")

    product.is_active = is_active

    db.commit()
    db.refresh(product)

    return product



def get_all_platform_orders(db: Session) -> list[Order]:
    """Return all customer orders for admin management."""

    statement = select(Order).order_by(Order.created_at.desc())

    return list(db.scalars(statement).all())



def get_all_platform_vendors(db: Session) -> list[Vendor]:
    """Return all registered vendors for admin management."""

    return get_all_vendors(db)
