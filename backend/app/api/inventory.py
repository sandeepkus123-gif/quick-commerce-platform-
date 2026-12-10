
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_roles
from app.db.dependencies import get_db
from app.models.enums import UserRole, VendorStatus
from app.models.user import User
from app.repositories.vendor_repository import get_vendor_by_user_id
from app.schemas.inventory import InventoryUpdate, InventoryResponse
from app.services.inventory_service import set_product_inventory


router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.put("/{product_id}", response_model=InventoryResponse)
def update_product_stock(
    product_id: int,
    inventory_data: InventoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.VENDOR)),
):
    """Allow approved vendors to manage their product stock."""

    vendor = get_vendor_by_user_id(db, current_user.id)

    if not vendor or vendor.status != VendorStatus.APPROVED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vendor account is not approved",
        )

    try:
        return set_product_inventory(
            db=db,
            product_id=product_id,
            vendor_id=vendor.id,
            quantity=inventory_data.quantity,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
