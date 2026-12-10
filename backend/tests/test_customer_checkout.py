from decimal import Decimal
import unittest

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import Category, Inventory, Order, OrderItem, Product, User, Vendor
from app.schemas.order import OrderItemCreate
from app.services.order_service import create_customer_order


class CustomerCheckoutTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        self.addCleanup(self.engine.dispose)
        Base.metadata.create_all(self.engine)
        with Session(self.engine) as db, db.begin():
            db.add_all([
                User(id=1, full_name="Test Customer", email="customer@example.com", hashed_password="unused"),
                User(id=2, full_name="Test Vendor", email="vendor@example.com", hashed_password="unused"),
                Vendor(id=1, user_id=2, store_name="Test Store"),
                Category(id=1, name="Groceries"),
                Product(id=1, vendor_id=1, category_id=1, name="Salt", unit="1 kg", price=Decimal("28.50")),
                Product(id=2, vendor_id=1, category_id=1, name="Milk", unit="500 ml", price=Decimal("34.25")),
                Inventory(product_id=1, quantity=5),
                Inventory(product_id=2, quantity=8),
            ])

    def checkout(self, *lines):
        items = [OrderItemCreate(product_id=product_id, quantity=quantity) for product_id, quantity in lines]
        with Session(self.engine, autoflush=False) as db:
            return create_customer_order(db, customer_id=1, items=items)

    def test_duplicate_lines_exceeding_stock_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Insufficient stock for product Salt"):
            self.checkout((1, 3), (1, 3))

    def test_duplicate_lines_within_stock_preserve_lines_and_server_prices(self):
        order = self.checkout((1, 2), (1, 3))

        self.assertEqual(order.total_amount, Decimal("142.50"))
        with Session(self.engine) as db:
            lines = db.scalars(
                select(OrderItem).where(OrderItem.order_id == order.id).order_by(OrderItem.id)
            ).all()
            self.assertEqual(
                [(line.product_id, line.quantity, line.unit_price, line.subtotal) for line in lines],
                [
                    (1, 2, Decimal("28.50"), Decimal("57.00")),
                    (1, 3, Decimal("28.50"), Decimal("85.50")),
                ],
            )
            self.assertEqual(db.scalar(select(Inventory.quantity).where(Inventory.product_id == 1)), 0)

    def test_checkout_with_different_products_deducts_each_quantity(self):
        order = self.checkout((1, 1), (2, 2))

        self.assertEqual(order.total_amount, Decimal("97.00"))
        with Session(self.engine) as db:
            quantities = db.scalars(select(Inventory.quantity).order_by(Inventory.product_id)).all()
            self.assertEqual(quantities, [4, 6])

    def test_rejected_checkout_leaves_all_stock_and_orders_unchanged(self):
        with self.assertRaisesRegex(ValueError, "Insufficient stock for product Salt"):
            self.checkout((2, 2), (1, 3), (1, 3))

        with Session(self.engine) as db:
            self.assertEqual(db.scalars(select(Inventory.quantity).order_by(Inventory.product_id)).all(), [5, 8])
            self.assertIsNone(db.scalar(select(Order.id)))
            self.assertIsNone(db.scalar(select(OrderItem.id)))
