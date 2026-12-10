
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PaymentCreate(BaseModel):
    """Validate payment initiation data."""

    payment_method: str = Field(min_length=2, max_length=50)


class PaymentResponse(BaseModel):
    """Define payment information returned by APIs."""

    id: int
    order_id: int
    amount: Decimal
    payment_method: str
    payment_status: str
    transaction_reference: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
