
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CommissionCreate(BaseModel):
    """Validate commission calculation data."""

    order_id: int
    vendor_id: int
    commission_rate: Decimal = Field(
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2,
    )


class CommissionResponse(BaseModel):
    """Define commission information returned by APIs."""

    id: int
    order_id: int
    vendor_id: int
    commission_rate: Decimal
    commission_amount: Decimal
    settlement_status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
