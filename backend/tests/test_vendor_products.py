import json
import unittest
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token
from app.db.base import Base
from app.db.dependencies import get_db
from app.main import app
from app.models import Category, Product, User, Vendor
from app.models.enums import UserRole, VendorStatus


class VendorProductTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        with Session(engine) as db, db.begin():
            for user_id, vendor_status in (
                (1, VendorStatus.APPROVED),
                (2, VendorStatus.APPROVED),
                (3, VendorStatus.PENDING),
            ):
                db.add(User(
                    id=user_id, full_name=f"Vendor {user_id}", email=f"vendor{user_id}@example.com",
                    hashed_password="unused", role=UserRole.VENDOR,
                ))
                db.add(Vendor(
                    id=user_id + 10, user_id=user_id, store_name=f"Store {user_id}", status=vendor_status,
                ))
            db.add(User(
                id=4, full_name="Test Admin", email="admin@example.com",
                hashed_password="unused", role=UserRole.ADMIN,
            ))
            db.add(Category(id=1, name="Groceries"))
            db.add_all([
                Product(id=1, vendor_id=11, category_id=1, name="Salt", unit="1 kg", price=28),
                Product(id=2, vendor_id=12, category_id=1, name="Milk", unit="500 ml", price=34),
                Product(id=3, vendor_id=11, category_id=1, name="Tea", unit="100 g", price=45, is_active=False),
            ])

        def test_db():
            with Session(engine) as db:
                yield db

        self.engine = engine
        self.enterContext(patch.dict(app.dependency_overrides, {get_db: test_db}))

    async def get_products(self, user_id=None, query_string=b"", path="/api/v1/products"):
        headers = []
        if user_id is not None:
            token = create_access_token({"sub": str(user_id)})
            headers.append((b"authorization", f"Bearer {token}".encode()))

        messages = []

        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}

        async def send(message):
            messages.append(message)

        await app(
            {
                "type": "http",
                "asgi": {"version": "3.0", "spec_version": "2.5"},
                "http_version": "1.1",
                "method": "GET",
                "scheme": "http",
                "path": path,
                "query_string": query_string,
                "headers": headers,
            },
            receive,
            send,
        )
        body = b"".join(message.get("body", b"") for message in messages)
        return messages[0]["status"], json.loads(body)

    async def test_approved_vendor_lists_own_active_products(self):
        status, products = await self.get_products(user_id=1)

        self.assertEqual(status, 200)
        self.assertEqual([product["id"] for product in products], [1])
        self.assertEqual(products[0]["name"], "Salt")
        self.assertEqual(products[0]["price"], "28.00")
        self.assertTrue(products[0]["is_active"])

    async def test_request_cannot_select_another_vendor(self):
        status, products = await self.get_products(user_id=1, query_string=b"vendor_id=12")

        self.assertEqual(status, 200)
        self.assertEqual([product["vendor_id"] for product in products], [11])

    async def test_anonymous_request_is_rejected(self):
        status, _ = await self.get_products()
        self.assertEqual(status, 401)

    async def test_pending_vendor_is_forbidden(self):
        status, body = await self.get_products(user_id=3)
        self.assertEqual(status, 403)
        self.assertEqual(body["detail"], "Vendor account is not approved")

    async def test_vendor_with_no_active_products_receives_empty_array(self):
        with Session(self.engine) as db, db.begin():
            db.get(Product, 1).is_active = False

        self.assertEqual(await self.get_products(user_id=1), (200, []))

    async def test_admin_lists_active_and_inactive_products(self):
        status, products = await self.get_products(user_id=4, path="/api/v1/admin/products")

        self.assertEqual(status, 200)
        self.assertEqual(
            [(product["id"], product["is_active"]) for product in products],
            [(2, True), (1, True), (3, False)],
        )

    async def test_non_admin_cannot_access_admin_product_list(self):
        status, _ = await self.get_products(user_id=1, path="/api/v1/admin/products")
        self.assertEqual(status, 403)

    async def test_customer_product_list_still_excludes_inactive_products(self):
        status, products = await self.get_products(path="/api/v1/customer/products")
        self.assertEqual(status, 200)
        self.assertEqual([product["id"] for product in products], [2, 1])
