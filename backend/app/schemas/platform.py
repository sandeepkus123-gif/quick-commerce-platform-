
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PlatformCreate(BaseModel):
    """Validate external platform creation data."""

    name: str = Field(min_length=2, max_length=100)
    website_url: str | None = Field(default=None, max_length=500)


class PlatformResponse(BaseModel):
    """Define platform information returned by APIs."""

    id: int
    name: str
    website_url: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
