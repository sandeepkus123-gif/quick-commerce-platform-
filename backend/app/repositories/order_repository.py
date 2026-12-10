
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_item import OrderItem


def get_order_by_id(db: Session, order_id: int) -> Order | None:
    """Find an order by ID."""

    statement = select(Order).where(Order.id == order_id)

    return db.scalar(statement)


def get_orders_by_customer(
    db: Session,
    customer_id: int,
) -> list[Order]:
    """Fetch orders belonging to a customer."""

    statement = (
        select(Order)
        .where(Order.customer_id == customer_id)
        .order_by(Order.created_at.desc())
    )

    return list(db.scalars(statement).all())


def create_order(
    db: Session,
    customer_id: int,
    total_amount,
) -> Order:
    """Create a new customer order."""

    order = Order(
        customer_id=customer_id,
        total_amount=total_amount,
    )

    db.add(order)
    db.flush()

    return order


def create_order_item(
    db: Session,
    order_id: int,
    product_id: int,
    quantity: int,
    unit_price,
    subtotal,
) -> OrderItem:
    """Add a product to an order."""

    order_item = OrderItem(
        order_id=order_id,
        product_id=product_id,
        quantity=quantity,
        unit_price=unit_price,
        subtotal=subtotal,
    )

    db.add(order_item)

    return order_item
