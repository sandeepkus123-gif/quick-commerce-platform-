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
from app.models import User, Vendor
from app.models.enums import UserRole, VendorStatus


class VendorRegistrationTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        self.addCleanup(self.engine.dispose)
        Base.metadata.create_all(self.engine)
        with Session(self.engine) as db, db.begin():
            for user_id, role in (
                (1, UserRole.CUSTOMER),
                (2, UserRole.VENDOR),
                (3, UserRole.ADMIN),
                (4, UserRole.CUSTOMER),
            ):
                db.add(User(
                    id=user_id,
                    full_name=f"Test User {user_id}",
                    email=f"user{user_id}@example.com",
                    hashed_password="unused",
                    role=role,
                ))
            db.add_all([
                Vendor(user_id=2, store_name="Existing Vendor", status=VendorStatus.APPROVED),
                Vendor(user_id=4, store_name="Existing Application", status=VendorStatus.PENDING),
            ])

        def test_db():
            with Session(self.engine) as db:
                yield db

        self.enterContext(patch.dict(app.dependency_overrides, {get_db: test_db}))

    async def register(self, user_id=None):
        headers = [(b"content-type", b"application/json")]
        if user_id is not None:
            token = create_access_token({"sub": str(user_id)})
            headers.append((b"authorization", f"Bearer {token}".encode()))

        messages = []

        async def receive():
            return {"type": "http.request", "body": b'{"store_name":"Test Store"}', "more_body": False}

        async def send(message):
            messages.append(message)

        await app(
            {
                "type": "http",
                "asgi": {"version": "3.0", "spec_version": "2.5"},
                "http_version": "1.1",
                "method": "POST",
                "scheme": "http",
                "path": "/api/v1/vendors/register",
                "query_string": b"",
                "headers": headers,
            },
            receive,
            send,
        )
        body = b"".join(message.get("body", b"") for message in messages)
        return messages[0]["status"], json.loads(body)

    async def test_customer_can_register_as_pending_vendor(self):
        status, vendor = await self.register(user_id=1)

        self.assertEqual(status, 201)
        self.assertEqual(vendor["user_id"], 1)
        self.assertEqual(vendor["status"], VendorStatus.PENDING.value)
        with Session(self.engine) as db:
            self.assertEqual(db.get(User, 1).role, UserRole.VENDOR)
            self.assertEqual(db.get(Vendor, vendor["id"]).status, VendorStatus.PENDING)

    async def test_vendor_cannot_register_again(self):
        status, _ = await self.register(user_id=2)
        self.assertEqual(status, 403)

    async def test_admin_cannot_register_or_lose_admin_role(self):
        status, _ = await self.register(user_id=3)

        self.assertEqual(status, 403)
        with Session(self.engine) as db:
            self.assertEqual(db.get(User, 3).role, UserRole.ADMIN)
            self.assertIsNone(db.scalar(select(Vendor.id).where(Vendor.user_id == 3)))

    async def test_anonymous_registration_is_rejected(self):
        status, _ = await self.register()
        self.assertEqual(status, 401)

    async def test_customer_with_existing_vendor_profile_receives_conflict(self):
        status, body = await self.register(user_id=4)

        self.assertEqual(status, 409)
        self.assertEqual(body, {"detail": "Vendor account already exists"})
        with Session(self.engine) as db:
            self.assertEqual(db.get(User, 4).role, UserRole.CUSTOMER)
