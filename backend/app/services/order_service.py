from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import OrderStatus
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.models.inventory import Inventory
from app.repositories.product_repository import get_product_by_id

def create_customer_order(
    db: Session,
    customer_id: int,
    items: list,
) -> Order:
    """Create an order after validating product availability and stock."""

    if not items:
        raise ValueError("Cart cannot be empty")

    order_items = []
    total_amount = Decimal("0.00")

    try:
        quantities_by_product = {}
        for item in items:
            quantities_by_product[item.product_id] = (
                quantities_by_product.get(item.product_id, 0) + item.quantity
            )

        inventory_by_product = {}
        prices_by_product = {}
        for product_id, quantity in quantities_by_product.items():
            product = get_product_by_id(db, product_id)

            if not product or not product.is_active:
                raise ValueError(
                    f"Product {product_id} not found"
                )

            # Lock inventory row to prevent concurrent stock updates.
            inventory_statement = (
                select(Inventory)
                .where(Inventory.product_id == product.id)
                .with_for_update()
            )
            inventory = db.scalar(inventory_statement)

            if not inventory or inventory.quantity < quantity:
                raise ValueError(
                    f"Insufficient stock for product {product.name}"
                )

            inventory_by_product[product_id] = inventory
            prices_by_product[product_id] = Decimal(str(product.price))

        for item in items:
            unit_price = prices_by_product[item.product_id]
            subtotal = unit_price * item.quantity

            order_items.append(
                OrderItem(
                    product_id=item.product_id,
                    quantity=item.quantity,
                    unit_price=unit_price,
                    subtotal=subtotal,
                )
            )

            total_amount += subtotal

        order = Order(
            customer_id=customer_id,
            total_amount=total_amount,
            status=OrderStatus.PENDING,
        )

        db.add(order)
        db.flush()

        for order_item in order_items:
            order_item.order_id = order.id
            db.add(order_item)

        # Reduce inventory only after all items pass validation.
        for product_id, inventory in inventory_by_product.items():
            inventory.quantity -= quantities_by_product[product_id]

        db.commit()
        db.refresh(order)

    except Exception:
        db.rollback()
        raise

    return order


def get_customer_orders(
    db: Session,
    customer_id: int,
) -> list[Order]:
    """Return all orders belonging to a customer."""

    statement = (
        select(Order)
        .where(Order.customer_id == customer_id)
        .order_by(Order.created_at.desc())
    )

    return list(db.scalars(statement).all())



def get_vendor_orders(
    db: Session,
    vendor_id: int,
) -> list[dict]:
    """Return vendor-specific items grouped by customer order."""

    statement = (
        select(Order, OrderItem)
        .join(OrderItem, OrderItem.order_id == Order.id)
        .join(Product, Product.id == OrderItem.product_id)
        .where(Product.vendor_id == vendor_id)
        .order_by(Order.created_at.desc())
    )

    results = db.execute(statement).all()

    vendor_orders = {}

    for order, order_item in results:
        if order.id not in vendor_orders:
            vendor_orders[order.id] = {
                "order_id": order.id,
                "customer_id": order.customer_id,
                "items": [],
                "vendor_total": Decimal("0.00"),
                "status": order.status,
                "created_at": order.created_at,
            }

        vendor_orders[order.id]["items"].append(order_item)

        vendor_orders[order.id]["vendor_total"] += order_item.subtotal

    return list(vendor_orders.values())




def update_vendor_order_status(
    db: Session,
    order_id: int,
    vendor_id: int,
    new_status: OrderStatus,
) -> Order:
    """Update status of an order containing this vendor's product."""

    statement = (
        select(Order)
        .join(OrderItem, OrderItem.order_id == Order.id)
        .join(Product, Product.id == OrderItem.product_id)
        .where(
            Order.id == order_id,
            Product.vendor_id == vendor_id,
        )
        .distinct()
    )

    order = db.scalar(statement)

    if not order:
        raise ValueError("Order not found")

    order.status = new_status
    db.commit()
    db.refresh(order)

    return order
