
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.payment import Payment


def get_payment_by_order(
    db: Session,
    order_id: int,
) -> Payment | None:
    """Find payment associated with an order."""

    statement = select(Payment).where(
        Payment.order_id == order_id
    )

    return db.scalar(statement)


def create_payment(
    db: Session,
    order_id: int,
    amount,
    payment_method: str,
) -> Payment:
    """Create a payment record for an order."""

    payment = Payment(
        order_id=order_id,
        amount=amount,
        payment_method=payment_method,
    )

    db.add(payment)
    db.commit()
    db.refresh(payment)

    return payment
