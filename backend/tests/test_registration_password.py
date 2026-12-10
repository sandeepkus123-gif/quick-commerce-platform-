import unittest

from pydantic import ValidationError

from app.schemas.user import UserCreate


class RegistrationPasswordTests(unittest.TestCase):
    def registration_data(self, password):
        return UserCreate(
            full_name="Test Customer",
            email="customer@example.com",
            password=password,
        )

    def test_password_within_byte_limit_is_accepted(self):
        password = "test-password"
        self.assertEqual(self.registration_data(password).password, password)

    def test_password_at_byte_limit_is_accepted(self):
        for password in ("a" * 72, "\u00e9" * 36):
            with self.subTest(characters=len(password)):
                self.assertEqual(len(password.encode("utf-8")), 72)
                self.assertEqual(self.registration_data(password).password, password)

    def test_password_over_byte_limit_is_rejected(self):
        with self.assertRaisesRegex(ValidationError, "at most 72 bytes"):
            self.registration_data("a" * 73)

    def test_unicode_password_over_byte_limit_is_rejected(self):
        password = "\u00e9" * 37
        self.assertEqual(len(password.encode("utf-8")), 74)

        with self.assertRaisesRegex(ValidationError, "at most 72 bytes") as error:
            self.registration_data(password)

        self.assertEqual(error.exception.errors()[0]["loc"], ("password",))
