
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class InventoryUpdate(BaseModel):
    """Validate inventory quantity updates."""

    quantity: int = Field(ge=0)


class InventoryResponse(BaseModel):
    """Define inventory information returned by APIs."""

    id: int
    product_id: int
    quantity: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
