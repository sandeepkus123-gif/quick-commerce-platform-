
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    """Validate product creation data."""

    category_id: int
    name: str = Field(min_length=2, max_length=200)
    brand: str | None = Field(default=None, max_length=100)
    description: str | None = None
    unit: str = Field(min_length=1, max_length=50)
    image_url: str | None = Field(default=None, max_length=500)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)


class ProductResponse(BaseModel):
    """Define product information returned by APIs."""

    id: int
    vendor_id: int
    category_id: int
    name: str
    brand: str | None
    description: str | None
    unit: str
    image_url: str | None
    price: Decimal
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
