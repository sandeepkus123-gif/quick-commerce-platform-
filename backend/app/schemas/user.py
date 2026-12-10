
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


BCRYPT_PASSWORD_MAX_BYTES = 72


class UserCreate(BaseModel):
    """Validate user registration data."""

    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)

    @field_validator("password")
    @classmethod
    def validate_password_byte_length(cls, password: str) -> str:
        if len(password.encode("utf-8")) > BCRYPT_PASSWORD_MAX_BYTES:
            raise ValueError(f"Password must be at most {BCRYPT_PASSWORD_MAX_BYTES} bytes in UTF-8")
        return password


class UserLogin(BaseModel):
    """Validate user login credentials."""

    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Define safe user information returned by APIs."""

    id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
