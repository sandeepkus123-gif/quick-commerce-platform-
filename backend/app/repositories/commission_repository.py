
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.commission import Commission


def get_commissions_by_vendor(
    db: Session,
    vendor_id: int,
) -> list[Commission]:
    """Fetch all commission records for a vendor."""

    statement = (
        select(Commission)
        .where(Commission.vendor_id == vendor_id)
        .order_by(Commission.created_at.desc())
    )

    return list(db.scalars(statement).all())


def get_commission_by_order_vendor(
    db: Session,
    order_id: int,
    vendor_id: int,
) -> Commission | None:
    """Find commission for a specific vendor and order."""

    statement = select(Commission).where(
        Commission.order_id == order_id,
        Commission.vendor_id == vendor_id,
    )

    return db.scalar(statement)


def create_commission(
    db: Session,
    order_id: int,
    vendor_id: int,
    commission_rate,
    commission_amount,
) -> Commission:
    """Create a commission record for a vendor order."""

    commission = Commission(
        order_id=order_id,
        vendor_id=vendor_id,
        commission_rate=commission_rate,
        commission_amount=commission_amount,
    )

    db.add(commission)
    db.commit()
    db.refresh(commission)

    return commission


def update_commission_settlement(
    db: Session,
    commission_id: int,
) -> Commission:
    """Mark a commission as settled."""

    statement = select(Commission).where(
        Commission.id == commission_id
    )
    commission = db.scalar(statement)

    if not commission:
        raise ValueError("Commission not found")

    if commission.settlement_status == "settled":
        raise ValueError("Commission is already settled")

    commission.settlement_status = "settled"

    db.commit()
    db.refresh(commission)

    return commission