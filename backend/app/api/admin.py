from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_roles
from app.db.dependencies import get_db
from app.models.user import User
from app.models.enums import UserRole, VendorStatus

from app.schemas.vendor import VendorResponse
from app.schemas.product import ProductResponse
from app.schemas.order import OrderResponse

from app.schemas.commission import CommissionResponse
from app.services.commission_service import settle_vendor_commission
from app.repositories.commission_repository import get_commissions_by_vendor

from app.services.admin_service import (
    update_vendor_status,
    get_all_platform_products,
    update_product_status,
    get_all_platform_orders,
    get_all_platform_vendors,
)
from app.schemas.commission import CommissionCreate, CommissionResponse
from app.services.commission_service import (
    calculate_vendor_commission,
    settle_vendor_commission,
)
from app.schemas.platform import PlatformCreate, PlatformResponse
from app.schemas.product_price import ProductPriceCreate, ProductPriceResponse
from app.services.product_price_service import add_platform_product_price
from app.services.platform_service import (
    register_platform,
    list_active_platforms,
)

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.patch(
    "/vendors/{vendor_id}/status",
    response_model=VendorResponse,
)
def change_vendor_status(
    vendor_id: int,
    vendor_status: VendorStatus,
    db: Session = Depends(get_db),
    admin=Depends(require_roles(UserRole.ADMIN)),
):
    """Allow admins to approve or reject vendor registrations."""

    try:
        return update_vendor_status(
            db,
            vendor_id,
            vendor_status,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.get("/products", response_model=list[ProductResponse])
def get_all_products_for_admin(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN)),
):
    return get_all_platform_products(db)



@router.patch("/products/{product_id}/status", response_model=ProductResponse)
def change_product_status(
    product_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN)),
):
    try:
        return update_product_status(
            db=db,
            product_id=product_id,
            is_active=is_active,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc



@router.get("/orders", response_model=list[OrderResponse])
def get_all_orders_for_admin(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN)),
):
    return get_all_platform_orders(db)

@router.get(
    "/vendors",
    response_model=list[VendorResponse],
)
def list_vendors(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Get all registered vendors."""
    return get_all_platform_vendors(db)


@router.get(
    "/commissions/vendors/{vendor_id}",
    response_model=list[CommissionResponse],
)
def list_vendor_commissions(
    vendor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Get commission records for a specific vendor."""

    return get_commissions_by_vendor(
        db=db,
        vendor_id=vendor_id,
    )


@router.patch(
    "/commissions/{commission_id}/settle",
    response_model=CommissionResponse,
)
def settle_commission(
    commission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Mark a vendor commission as settled."""

    try:
        return settle_vendor_commission(
            db=db,
            commission_id=commission_id,
        )
    except ValueError as exc:
        error_message = str(exc)

        error_status = (
            status.HTTP_404_NOT_FOUND
            if error_message == "Commission not found"
            else status.HTTP_409_CONFLICT
        )

        raise HTTPException(
            status_code=error_status,
            detail=error_message,
        ) from exc


@router.post(
    "/commissions",
    response_model=CommissionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_vendor_commission(
    commission_data: CommissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Calculate commission for a vendor's portion of an order."""

    try:
        return calculate_vendor_commission(
            db=db,
            order_id=commission_data.order_id,
            vendor_id=commission_data.vendor_id,
            commission_rate=commission_data.commission_rate,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.post(
    "/platforms",
    response_model=PlatformResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_platform(
    platform_data: PlatformCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Allow admins to register a new comparison platform."""

    try:
        return register_platform(
            db=db,
            platform_data=platform_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.get(
    "/platforms",
    response_model=list[PlatformResponse],
)
def get_platforms(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """List all active comparison platforms."""

    return list_active_platforms(db)


@router.post(
    "/platform-prices",
    response_model=ProductPriceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_platform_price(
    price_data: ProductPriceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """Allow admins to add product prices from external platforms."""

    try:
        return add_platform_product_price(
            db=db,
            price_data=price_data,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc