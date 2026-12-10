import json
import unittest
from unittest.mock import patch

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token
from app.db.base import Base
from app.db.dependencies import get_db
from app.main import app
from app.models import Category, Inventory, Order, Product, User, Vendor
from app.models.enums import UserRole, VendorStatus


class CustomerOrderAccessTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        self.addCleanup(self.engine.dispose)
        Base.metadata.create_all(self.engine)
        with Session(self.engine) as db, db.begin():
            for user_id, role in enumerate(
                (UserRole.CUSTOMER, UserRole.CUSTOMER, UserRole.VENDOR, UserRole.ADMIN),
                start=1,
            ):
                db.add(User(
                    id=user_id,
                    full_name=f"Test User {user_id}",
                    email=f"user{user_id}@example.com",
                    hashed_password="unused",
                    role=role,
                ))
            db.add_all([
                Vendor(id=1, user_id=3, store_name="Test Store", status=VendorStatus.APPROVED),
                Category(id=1, name="Groceries"),
                Product(id=1, vendor_id=1, category_id=1, name="Salt", unit="1 kg", price=28),
                Inventory(product_id=1, quantity=5),
                Order(id=10, customer_id=1, total_amount=28),
                Order(id=11, customer_id=2, total_amount=56),
            ])

        def test_db():
            with Session(self.engine, autoflush=False) as db:
                yield db

        self.enterContext(patch.dict(app.dependency_overrides, {get_db: test_db}))

    async def request_orders(self, method, user_id=None, query_string=b""):
        headers = [(b"content-type", b"application/json")]
        if user_id is not None:
            token = create_access_token({"sub": str(user_id)})
            headers.append((b"authorization", f"Bearer {token}".encode()))
        request_body = b'{"items":[{"product_id":1,"quantity":2}]}' if method == "POST" else b""
        messages = []

        async def receive():
            return {"type": "http.request", "body": request_body, "more_body": False}

        async def send(message):
            messages.append(message)

        await app(
            {
                "type": "http",
                "asgi": {"version": "3.0", "spec_version": "2.5"},
                "http_version": "1.1",
                "method": method,
                "scheme": "http",
                "path": "/api/v1/customer/orders",
                "query_string": query_string,
                "headers": headers,
            },
            receive,
            send,
        )
        body = b"".join(message.get("body", b"") for message in messages)
        return messages[0]["status"], json.loads(body)

    async def test_customer_can_create_order_for_own_account(self):
        status, order = await self.request_orders("POST", user_id=1)

        self.assertEqual(status, 200)
        self.assertEqual(order["customer_id"], 1)
        self.assertEqual(order["total_amount"], "56.00")
        with Session(self.engine) as db:
            self.assertEqual(db.get(Order, order["id"]).customer_id, 1)

    async def test_customer_history_only_shows_own_orders(self):
        status, orders = await self.request_orders("GET", user_id=1, query_string=b"customer_id=2")

        self.assertEqual(status, 200)
        self.assertEqual([(order["id"], order["customer_id"]) for order in orders], [(10, 1)])

    async def test_vendor_and_admin_receive_standard_forbidden_response(self):
        for user_id in (3, 4):
            for method in ("POST", "GET"):
                with self.subTest(user_id=user_id, method=method):
                    result = await self.request_orders(method, user_id=user_id)
                    self.assertEqual(result, (403, {"detail": "You do not have permission to perform this action"}))

        with Session(self.engine) as db:
            self.assertEqual(db.scalar(select(func.count(Order.id))), 2)
            self.assertEqual(db.scalar(select(Inventory.quantity)), 5)

    async def test_anonymous_requests_receive_unauthorized(self):
        for method in ("POST", "GET"):
            with self.subTest(method=method):
                status, _ = await self.request_orders(method)
                self.assertEqual(status, 401)
