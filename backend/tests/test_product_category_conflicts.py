import json
import unittest
from unittest.mock import patch

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token
from app.db.base import Base
from app.db.dependencies import get_db
from app.main import app
from app.models import Category, Inventory, Product, User, Vendor
from app.models.enums import UserRole, VendorStatus


class ProductCategoryConflictTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        self.addCleanup(self.engine.dispose)
        # SQLite does not enforce foreign keys unless explicitly enabled.
        with self.engine.connect() as connection:
            connection.exec_driver_sql("PRAGMA foreign_keys = ON")
        Base.metadata.create_all(self.engine)
        with Session(self.engine) as db, db.begin():
            db.add_all([
                User(id=1, full_name="Test Vendor", email="vendor@example.com",
                     hashed_password="unused", role=UserRole.VENDOR),
                User(id=2, full_name="Test Admin", email="admin@example.com",
                     hashed_password="unused", role=UserRole.ADMIN),
                Category(id=1, name="Groceries"),
                Category(id=2, name="Unused Category"),
            ])
            db.flush()
            db.add(Vendor(id=1, user_id=1, store_name="Store", status=VendorStatus.APPROVED))
            db.flush()
            db.add(Product(id=1, vendor_id=1, category_id=1, name="Salt", unit="1 kg", price=28))

        def test_db():
            with Session(self.engine) as db:
                yield db

        self.enterContext(patch.dict(app.dependency_overrides, {get_db: test_db}))

    async def request(self, method, path, user_id, payload=None):
        token = create_access_token({"sub": str(user_id)})
        request_body = b"" if payload is None else json.dumps(payload).encode()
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
                "path": path,
                "query_string": b"",
                "headers": [
                    (b"authorization", f"Bearer {token}".encode()),
                    (b"content-type", b"application/json"),
                ],
            },
            receive,
            send,
        )
        body = b"".join(message.get("body", b"") for message in messages)
        return messages[0]["status"], json.loads(body) if body else None

    async def test_product_creation_with_missing_category_returns_not_found(self):
        result = await self.request(
            "POST", "/api/v1/products", 1,
            {"name": "Sugar", "category_id": 99, "unit": "1 kg", "price": "42.00"},
        )

        self.assertEqual(result, (404, {"detail": "Category not found"}))
        with Session(self.engine) as db:
            self.assertEqual(db.scalars(select(Product.name)).all(), ["Salt"])

    async def test_product_update_with_missing_category_preserves_product(self):
        result = await self.request(
            "PUT", "/api/v1/products/1", 1,
            {"name": "Renamed Salt", "category_id": 99, "unit": "1 kg", "price": "35.00"},
        )

        self.assertEqual(result, (404, {"detail": "Category not found"}))
        with Session(self.engine) as db:
            product = db.get(Product, 1)
            self.assertEqual((product.name, product.category_id), ("Salt", 1))

    async def test_delete_referenced_category_returns_conflict(self):
        result = await self.request("DELETE", "/api/v1/admin/categories/1", 2)

        self.assertEqual(result, (409, {"detail": "Category cannot be deleted while it is referenced by products"}))
        with Session(self.engine) as db:
            self.assertIsNotNone(db.get(Category, 1))
            self.assertEqual(db.get(Product, 1).category_id, 1)

    async def test_delete_referenced_product_returns_conflict(self):
        with Session(self.engine) as db, db.begin():
            db.add(Inventory(id=1, product_id=1, quantity=3))

        result = await self.request("DELETE", "/api/v1/products/1", 1)

        self.assertEqual(
            result, (409, {"detail": "Product cannot be deleted while it is referenced by existing records"}),
        )
        with Session(self.engine) as db:
            self.assertIsNotNone(db.get(Product, 1))
            self.assertEqual(db.get(Inventory, 1).quantity, 3)

    async def test_valid_product_writes_and_unreferenced_deletes_still_succeed(self):
        payload = {"name": "Sugar", "category_id": 2, "unit": "1 kg", "price": "42.00"}
        status, product = await self.request("POST", "/api/v1/products", 1, payload)
        self.assertEqual(status, 201)
        path = f"/api/v1/products/{product['id']}"

        status, updated = await self.request("PUT", path, 1, dict(payload, price="43.00"))
        self.assertEqual(status, 200)
        self.assertEqual(updated["price"], "43.00")
        self.assertEqual(await self.request("DELETE", path, 1), (204, None))
        self.assertEqual(
            await self.request("DELETE", "/api/v1/admin/categories/2", 2),
            (200, {"message": "Category deleted successfully"}),
        )
