from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import require_roles
from app.db.dependencies import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.repositories.category_repository import get_all_categories
from app.schemas.category import CategoryResponse
from app.schemas.order import OrderCreate, OrderResponse
from app.schemas.product import ProductResponse
from app.services.order_service import (
    create_customer_order,
    get_customer_orders,
)
from app.services.product_service import (
    get_product_details,
    list_products,
    search_products,
)

router = APIRouter(prefix="/customer", tags=["Customer"])


@router.get(
    "/categories",
    response_model=list[CategoryResponse],
    dependencies=[Depends(require_roles(UserRole.CUSTOMER))],
)
def get_customer_categories(db: Session = Depends(get_db)):
    """List categories for marketplace filtering."""
    return get_all_categories(db)


@router.get("/products", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    """Get all active products."""
    return list_products(db)


# Keep search route before the dynamic product_id route.
@router.get("/products/search", response_model=list[ProductResponse])
def search_customer_products(
    search: str | None = None,
    category_id: int | None = None,
    db: Session = Depends(get_db),
):
    """Search products by name and category."""
    return search_products(
        db=db,
        search=search,
        category_id=category_id,
    )


@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
):
    """Get product details by ID."""
    try:
        return get_product_details(db, product_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.post("/orders", response_model=OrderResponse)
def checkout(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
):
    """Create an order for the authenticated customer."""
    try:
        return create_customer_order(
            db=db,
            customer_id=current_user.id,
            items=order_data.items,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@router.get("/orders", response_model=list[OrderResponse])
def get_order_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
):
    """Get order history for the authenticated customer."""
    return get_customer_orders(
        db=db,
        customer_id=current_user.id,
    )
