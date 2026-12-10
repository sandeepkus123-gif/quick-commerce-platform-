
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.platform import Platform


def get_platform_by_id(
    db: Session,
    platform_id: int,
) -> Platform | None:
    """Find a platform by ID."""

    statement = select(Platform).where(
        Platform.id == platform_id
    )

    return db.scalar(statement)


def get_all_active_platforms(db: Session) -> list[Platform]:
    """Fetch all active external platforms."""

    statement = (
        select(Platform)
        .where(Platform.is_active.is_(True))
        .order_by(Platform.name)
    )

    return list(db.scalars(statement).all())


def create_platform(
    db: Session,
    name: str,
    website_url: str | None = None,
) -> Platform:
    """Register a new external platform."""

    platform = Platform(
        name=name,
        website_url=website_url,
    )

    db.add(platform)
    db.commit()
    db.refresh(platform)

    return platform
