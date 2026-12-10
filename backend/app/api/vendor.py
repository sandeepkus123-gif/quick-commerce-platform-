
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.vendor import VendorCreate, VendorResponse
from app.services.vendor_service import register_vendor
from app.schemas.order import VendorOrderResponse
from app.core.dependencies import require_roles
from app.models.enums import UserRole, VendorStatus, OrderStatus
from app.repositories.vendor_repository import get_vendor_by_user_id
from app.services.order_service import get_vendor_orders

from app.models.enums import OrderStatus
from app.services.order_service import update_vendor_order_status

router = APIRouter(prefix="/vendors", tags=["Vendors"])


@router.post(
    "/register",
    response_model=VendorResponse,
    status_code=status.HTTP_201_CREATED,
)
def vendor_registration(
    vendor_data: VendorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
):
    """Register the logged-in customer as a vendor."""

    try:
        return register_vendor(db, current_user, vendor_data)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc



@router.get(
    "/orders",
    response_model=list[VendorOrderResponse],
)
def get_vendor_order_list(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.VENDOR)),
):
    vendor = get_vendor_by_user_id(db, current_user.id)

    if not vendor:
        raise HTTPException(
            status_code=404,
            detail="Vendor not found",
        )

    if vendor.status != VendorStatus.APPROVED:
        raise HTTPException(
            status_code=403,
            detail="Vendor account is not approved",
        )

    return get_vendor_orders(db, vendor.id)


@router.patch("/orders/{order_id}/status")
def update_order_status(
    order_id: int,
    new_status: OrderStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.VENDOR)),
):
    vendor = get_vendor_by_user_id(db, current_user.id)

    if not vendor or vendor.status != VendorStatus.APPROVED:
        raise HTTPException(
            status_code=403,
            detail="Vendor account is not approved",
        )

    try:
        return update_vendor_order_status(
            db=db,
            order_id=order_id,
            vendor_id=vendor.id,
            new_status=new_status,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

