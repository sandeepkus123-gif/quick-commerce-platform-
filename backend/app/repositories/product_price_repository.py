
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models.platform import Platform

from app.models.product_price import ProductPrice


def get_prices_by_product(
    db: Session,
    product_id: int,
) -> list[ProductPrice]:
    """Fetch all platform prices for a product."""

    statement = (
        select(ProductPrice)
        .where(ProductPrice.product_id == product_id)
        .order_by(ProductPrice.price)
    )

    return list(db.scalars(statement).all())


def get_available_prices_by_product(
    db: Session,
    product_id: int,
) -> list[ProductPrice]:
    """Fetch only available platform prices."""

    statement = (
        select(ProductPrice)
        .where(
            ProductPrice.product_id == product_id,
            ProductPrice.is_available.is_(True),
        )
        .order_by(ProductPrice.price)
    )

    return list(db.scalars(statement).all())


def create_product_price(
    db: Session,
    product_id: int,
    platform_id: int,
    platform_product_name: str,
    price,
    original_price=None,
    discount_percentage=None,
    is_available: bool = True,
    product_url: str | None = None,
    delivery_minutes: int | None = None,
) -> ProductPrice:
    """Save a collected platform product price."""

    product_price = ProductPrice(
        product_id=product_id,
        platform_id=platform_id,
        platform_product_name=platform_product_name,
        price=price,
        original_price=original_price,
        discount_percentage=discount_percentage,
        is_available=is_available,
        product_url=product_url,
        delivery_minutes=delivery_minutes,
    )

    db.add(product_price)
    db.commit()
    db.refresh(product_price)

    return product_price


def get_product_prices_with_platform(
    db: Session,
    product_id: int,
    available_only: bool = False,
    sort_order: str = "asc",
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
) -> list:
    """Fetch platform prices with availability filtering and sorting."""

    # Select the latest observation before filtering by price or availability.
    latest = (
        select(
            ProductPrice.id,
            func.row_number().over(
                partition_by=ProductPrice.platform_id,
                order_by=(ProductPrice.last_updated.desc(), ProductPrice.id.desc()),
            ).label("position"),
        )
        .where(ProductPrice.product_id == product_id)
        .subquery()
    )
    statement = (
        select(ProductPrice, Platform.name)
        .join(latest, latest.c.id == ProductPrice.id)
        .join(
            Platform,
            Platform.id == ProductPrice.platform_id,
        )
        .where(latest.c.position == 1, Platform.is_active.is_(True))
    )

    if available_only:
        statement = statement.where(
            ProductPrice.is_available.is_(True)
        )

    if min_price is not None:
        statement = statement.where(ProductPrice.price >= min_price)
    if max_price is not None:
        statement = statement.where(ProductPrice.price <= max_price)

    if sort_order == "desc":
        statement = statement.order_by(ProductPrice.price.desc())
    else:
        statement = statement.order_by(ProductPrice.price.asc())

    return list(db.execute(statement).all())
