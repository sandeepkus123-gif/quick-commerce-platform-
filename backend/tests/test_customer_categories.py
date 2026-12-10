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
from app.models import Category, User
from app.models.enums import UserRole


class CustomerCategoryTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        with Session(engine) as db, db.begin():
            db.add_all([
                User(id=1, full_name="Test Customer", email="customer@example.com",
                     hashed_password="unused", role=UserRole.CUSTOMER),
                User(id=2, full_name="Test Vendor", email="vendor@example.com",
                     hashed_password="unused", role=UserRole.VENDOR),
                User(id=3, full_name="Test Admin", email="admin@example.com",
                     hashed_password="unused", role=UserRole.ADMIN),
            ])

        def test_db():
            with Session(engine) as db:
                yield db

        self.engine = engine
        self.enterContext(patch.dict(app.dependency_overrides, {get_db: test_db}))

    async def get_categories(self, user_id=None, path="/api/v1/customer/categories"):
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
                "query_string": b"",
                "headers": headers,
            },
            receive,
            send,
        )
        body = b"".join(message.get("body", b"") for message in messages)
        return messages[0]["status"], json.loads(body)

    async def test_customer_receives_categories_in_name_order(self):
        with Session(self.engine) as db, db.begin():
            db.add_all([
                Category(id=10, name="Snacks"),
                Category(id=11, name="Dairy", description="Milk and cheese"),
            ])

        status, categories = await self.get_categories(user_id=1)

        self.assertEqual(status, 200)
        self.assertEqual([category["name"] for category in categories], ["Dairy", "Snacks"])
        self.assertEqual(categories[0]["id"], 11)
        self.assertEqual(categories[0]["description"], "Milk and cheese")
        self.assertIn("created_at", categories[0])
        self.assertIsNone(categories[1]["description"])

    async def test_customer_receives_empty_array_when_no_categories_exist(self):
        self.assertEqual(await self.get_categories(user_id=1), (200, []))

    async def test_anonymous_request_is_rejected(self):
        status, _ = await self.get_categories()
        self.assertEqual(status, 401)

    async def test_vendor_is_forbidden(self):
        status, _ = await self.get_categories(user_id=2)
        self.assertEqual(status, 403)

    async def test_admin_receives_categories_in_name_order(self):
        with Session(self.engine) as db, db.begin():
            db.add_all([
                Category(id=10, name="Snacks"),
                Category(id=11, name="Dairy", description="Milk and cheese"),
            ])

        status, categories = await self.get_categories(user_id=3, path="/api/v1/admin/categories")

        self.assertEqual(status, 200)
        self.assertEqual([category["name"] for category in categories], ["Dairy", "Snacks"])
        self.assertEqual(categories[0]["id"], 11)
        self.assertEqual(categories[0]["description"], "Milk and cheese")
        self.assertIn("created_at", categories[0])

    async def test_non_admins_are_forbidden_from_admin_list(self):
        for user_id in (1, 2):
            with self.subTest(user_id=user_id):
                status, _ = await self.get_categories(user_id=user_id, path="/api/v1/admin/categories")
                self.assertEqual(status, 403)

    async def test_admin_receives_empty_array_when_no_categories_exist(self):
        self.assertEqual(await self.get_categories(user_id=3, path="/api/v1/admin/categories"), (200, []))

    async def test_anonymous_request_to_admin_list_is_rejected(self):
        status, _ = await self.get_categories(path="/api/v1/admin/categories")
        self.assertEqual(status, 401)
