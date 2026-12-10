from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.product_price import ProductPriceComparisonResponse
from app.services.product_price_service import (
    compare_product_prices,
    search_products_with_prices,
)


router = APIRouter(
    prefix="/price-comparison",
    tags=["Price Comparison"],
)

PriceFilter = Annotated[Decimal | None, Query(ge=0, max_digits=10, decimal_places=2)]


def validate_price_range(min_price: Decimal | None, max_price: Decimal | None):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=400, detail="Minimum price cannot exceed maximum price")


@router.get(
    "/products/{product_id}",
    response_model=ProductPriceComparisonResponse,
)
def get_product_price_comparison(
    product_id: int,
    available_only: bool = False,
    sort_order: str = "asc",
    db: Session = Depends(get_db),
    min_price: PriceFilter = None,
    max_price: PriceFilter = None,
):
    """Compare product prices with filtering and sorting."""

    if sort_order not in ("asc", "desc"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="sort_order must be 'asc' or 'desc'",
        )

    validate_price_range(min_price, max_price)
    try:
        return compare_product_prices(
            db=db,
            product_id=product_id,
            available_only=available_only,
            sort_order=sort_order,
            min_price=min_price,
            max_price=max_price,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.get(
    "/search",
    response_model=list[ProductPriceComparisonResponse],
)
def search_product_prices(
    query: str,
    available_only: bool = False,
    sort_order: str = "asc",
    db: Session = Depends(get_db),
    min_price: PriceFilter = None,
    max_price: PriceFilter = None,
):
    """Search products with price filtering and sorting."""

    if sort_order not in ("asc", "desc"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="sort_order must be 'asc' or 'desc'",
        )

    validate_price_range(min_price, max_price)
    try:
        return search_products_with_prices(
            db=db,
            search_query=query,
            available_only=available_only,
            sort_order=sort_order,
            min_price=min_price,
            max_price=max_price,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
