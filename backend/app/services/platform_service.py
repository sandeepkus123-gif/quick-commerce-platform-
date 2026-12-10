
from sqlalchemy.orm import Session

from app.repositories.platform_repository import (
    create_platform,
    get_all_active_platforms,
    get_platform_by_id,
)
from app.schemas.platform import PlatformCreate


def register_platform(
    db: Session,
    platform_data: PlatformCreate,
):
    """Register a new external platform."""

    existing_platforms = get_all_active_platforms(db)

    for platform in existing_platforms:
        if platform.name.lower() == platform_data.name.lower():
            raise ValueError("Platform already exists")

    return create_platform(
        db=db,
        name=platform_data.name,
        website_url=platform_data.website_url,
    )


def list_active_platforms(db: Session):
    """Return all active external platforms."""

    return get_all_active_platforms(db)


def get_platform(db: Session, platform_id: int):
    """Return a platform by ID."""

    platform = get_platform_by_id(db, platform_id)

    if not platform or not platform.is_active:
        raise ValueError("Platform not found")

    return platform
