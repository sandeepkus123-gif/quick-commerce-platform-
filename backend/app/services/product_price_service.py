from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories.product_price_repository import (
    get_product_prices_with_platform,
)
from app.repositories.product_repository import (
    get_product_by_id,
    search_products_by_name,
)
from app.schemas.product_price import (
    PlatformPriceComparison,
    ProductPriceComparisonResponse,
)
from app.repositories.product_price_repository import create_product_price
from app.repositories.platform_repository import get_platform_by_id
from app.schemas.product_price import ProductPriceCreate


def compare_product_prices(
    db: Session,
    product_id: int,
    available_only: bool = False,
    sort_order: str = "asc",
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
) -> ProductPriceComparisonResponse:
    """Compare prices of a product across available platforms."""

    product = get_product_by_id(db, product_id)

    if not product or not product.is_active:
        raise ValueError("Product not found")

    price_records = get_product_prices_with_platform(
        db=db,
        product_id=product_id,
        available_only=available_only,
        sort_order=sort_order,
        min_price=min_price,
        max_price=max_price,
    )

    prices = [
        PlatformPriceComparison(
            platform_name=platform_name,
            platform_product_name=record.platform_product_name,
            price=record.price,
            original_price=record.original_price,
            discount_percentage=record.discount_percentage,
            is_available=record.is_available,
            product_url=record.product_url,
            delivery_minutes=record.delivery_minutes,
            last_updated=record.last_updated,
        )
        for record, platform_name in price_records
    ]

    available_prices = [
        record.price
        for record, _ in price_records
        if record.is_available
    ]

    lowest_price = (
        min(available_prices)
        if available_prices
        else None
    )

    return ProductPriceComparisonResponse(
        product_id=product.id,
        product_name=product.name,
        image_url=product.image_url,
        lowest_price=lowest_price,
        prices=prices,
    )


def search_products_with_prices(
    db: Session,
    search_query: str,
    available_only: bool = False,
    sort_order: str = "asc",
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
) -> list[ProductPriceComparisonResponse]:
    """Search products and return filtered, sorted platform prices."""

    search_query = search_query.strip()

    if not search_query:
        raise ValueError("Search query cannot be empty")

    products = search_products_by_name(
        db=db,
        search_query=search_query,
    )

    comparisons = [
        compare_product_prices(
            db=db,
            product_id=product.id,
            available_only=available_only,
            sort_order=sort_order,
            min_price=min_price,
            max_price=max_price,
        )
        for product in products
    ]
    if available_only or min_price is not None or max_price is not None:
        return [comparison for comparison in comparisons if comparison.prices]
    return comparisons


def add_platform_product_price(
    db: Session,
    price_data: ProductPriceCreate,
):
    """Add a product's price from an external platform."""

    product = get_product_by_id(db, price_data.product_id)

    if not product or not product.is_active:
        raise ValueError("Product not found")

    platform = get_platform_by_id(db, price_data.platform_id)

    if not platform or not platform.is_active:
        raise ValueError("Platform not found or inactive")

    if (
        price_data.original_price is not None
        and price_data.original_price < price_data.price
    ):
        raise ValueError("Original price cannot be lower than selling price")

    return create_product_price(
        db=db,
        product_id=price_data.product_id,
        platform_id=price_data.platform_id,
        platform_product_name=price_data.platform_product_name,
        price=price_data.price,
        original_price=price_data.original_price,
        discount_percentage=price_data.discount_percentage,
        is_available=price_data.is_available,
        product_url=price_data.product_url,
        delivery_minutes=price_data.delivery_minutes,
    )
