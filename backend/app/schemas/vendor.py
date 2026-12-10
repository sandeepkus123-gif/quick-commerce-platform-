
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import VendorStatus


class VendorCreate(BaseModel):
    """Validate vendor store registration data."""

    store_name: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=500)


class VendorResponse(BaseModel):
    """Define vendor information returned by APIs."""

    id: int
    user_id: int
    store_name: str
    description: str | None
    status: VendorStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
