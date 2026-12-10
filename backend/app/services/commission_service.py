from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.commission import Commission
from app.models.order_item import OrderItem
from app.models.product import Product
from app.repositories.commission_repository import (
    create_commission,
    get_commission_by_order_vendor,
    update_commission_settlement,
)



def calculate_vendor_commission(
    db: Session,
    order_id: int,
    vendor_id: int,
    commission_rate: Decimal,
) -> Commission:
    """Calculate and save commission for one vendor in an order."""

    if commission_rate < 0 or commission_rate > 100:
        raise ValueError("Commission rate must be between 0 and 100")

    # Prevent duplicate commission records.
    existing = get_commission_by_order_vendor(
        db,
        order_id,
        vendor_id,
    )

    if existing:
        raise ValueError("Commission already exists for this vendor order")

    # Calculate only this vendor's order item subtotal.
    statement = (
        select(OrderItem)
        .join(Product, Product.id == OrderItem.product_id)
        .where(
            OrderItem.order_id == order_id,
            Product.vendor_id == vendor_id,
        )
    )

    order_items = list(db.scalars(statement).all())

    if not order_items:
        raise ValueError("No order items found for this vendor")

    vendor_order_amount = sum(
        (item.subtotal for item in order_items),
        Decimal("0.00"),
    )

    commission_amount = (
        vendor_order_amount * commission_rate / Decimal("100")
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return create_commission(
        db=db,
        order_id=order_id,
        vendor_id=vendor_id,
        commission_rate=commission_rate,
        commission_amount=commission_amount,
    )


def settle_vendor_commission(
    db: Session,
    commission_id: int,
) -> Commission:
    """Settle a pending vendor commission."""

    return update_commission_settlement(
        db=db,
        commission_id=commission_id,
    )