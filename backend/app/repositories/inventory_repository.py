
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.inventory import Inventory


def get_inventory_by_product(
    db: Session,
    product_id: int,
) -> Inventory | None:
    """Find inventory record for a product."""

    statement = select(Inventory).where(
        Inventory.product_id == product_id
    )

    return db.scalar(statement)


def create_inventory(
    db: Session,
    product_id: int,
    quantity: int = 0,
) -> Inventory:
    """Create an inventory record for a product."""

    inventory = Inventory(
        product_id=product_id,
        quantity=quantity,
    )

    db.add(inventory)
    db.commit()
    db.refresh(inventory)

    return inventory


def update_inventory(
    db: Session,
    inventory: Inventory,
    quantity: int,
) -> Inventory:
    """Update available product quantity."""

    inventory.quantity = quantity

    db.commit()
    db.refresh(inventory)

    return inventory
