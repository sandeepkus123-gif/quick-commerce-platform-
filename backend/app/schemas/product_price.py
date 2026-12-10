
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductPriceCreate(BaseModel):
    """Validate external platform product price data."""

    product_id: int
    platform_id: int
    platform_product_name: str = Field(min_length=2, max_length=200)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    original_price: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    discount_percentage: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2,
    )
    is_available: bool = True
    product_url: str | None = Field(default=None, max_length=500)
    delivery_minutes: int | None = Field(default=None, gt=0, le=1440)


class ProductPriceResponse(BaseModel):
    """Define external product price information returned by APIs."""

    id: int
    product_id: int
    platform_id: int
    platform_product_name: str
    price: Decimal
    original_price: Decimal | None
    discount_percentage: Decimal | None
    is_available: bool
    product_url: str | None
    delivery_minutes: int | None
    last_updated: datetime

    model_config = ConfigDict(from_attributes=True)



class PlatformPriceComparison(BaseModel):
    """Represent one platform's price for a product."""

    platform_name: str
    platform_product_name: str
    price: Decimal
    original_price: Decimal | None
    discount_percentage: Decimal | None
    is_available: bool
    product_url: str | None
    delivery_minutes: int | None
    last_updated: datetime


class ProductPriceComparisonResponse(BaseModel):
    """Return product details with prices across platforms."""

    product_id: int
    product_name: str
    image_url: str | None
    lowest_price: Decimal | None
    prices: list[PlatformPriceComparison]
