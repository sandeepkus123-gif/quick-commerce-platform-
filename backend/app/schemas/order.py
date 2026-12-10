
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import OrderStatus


class OrderItemCreate(BaseModel):
    """Validate individual products in an order."""

    product_id: int
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    """Validate customer order creation data."""

    items: list[OrderItemCreate] = Field(min_length=1)


class OrderItemResponse(BaseModel):
    """Define individual order item information."""

    id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    subtotal: Decimal

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    """Define order information returned by APIs."""

    id: int
    customer_id: int
    total_amount: Decimal
    status: OrderStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VendorOrderResponse(BaseModel):
    """Return only a vendor's portion of a customer order."""

    order_id: int
    customer_id: int
    items: list[OrderItemResponse]
    vendor_total: Decimal
    status: OrderStatus
    created_at: datetime