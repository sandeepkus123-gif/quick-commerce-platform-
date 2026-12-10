
from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.repositories.inventory_repository import (
    get_inventory_by_product,
    create_inventory,
    update_inventory,
)
from app.repositories.product_repository import get_product_by_id


def set_product_inventory(
    db: Session,
    product_id: int,
    vendor_id: int,
    quantity: int,
) -> Inventory:
    """Create or update inventory for a vendor's product."""

    product = get_product_by_id(db, product_id)

    if not product or product.vendor_id != vendor_id:
        raise ValueError("Product not found")

    inventory = get_inventory_by_product(db, product_id)

    if inventory:
        return update_inventory(db, inventory, quantity)

    return create_inventory(db, product_id, quantity)
