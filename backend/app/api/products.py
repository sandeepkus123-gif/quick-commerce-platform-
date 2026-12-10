
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_roles
from app.db.dependencies import get_db
from app.models.enums import UserRole, VendorStatus
from app.models.user import User
from app.repositories.product_repository import get_products_by_vendor
from app.repositories.vendor_repository import get_vendor_by_user_id
from app.schemas.product import ProductCreate, ProductResponse
from app.services.product_service import (
    add_product,
    update_product,
    delete_product,
)

router = APIRouter(prefix="/products", tags=["Products"])


def get_approved_vendor(db: Session, user: User):
    """Get the approved vendor account for the logged-in user."""

    vendor = get_vendor_by_user_id(db, user.id)

    if not vendor or vendor.status != VendorStatus.APPROVED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Vendor account is not approved",
        )

    return vendor


@router.get("", response_model=list[ProductResponse])
def list_vendor_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.VENDOR)),
):
    """List active products owned by the logged-in vendor."""
    vendor = get_approved_vendor(db, current_user)
    return get_products_by_vendor(db, vendor.id)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_vendor_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.VENDOR)),
):
    vendor = get_approved_vendor(db, current_user)

    try:
        return add_product(db, vendor.id, product_data)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product could not be created because it conflicts with existing data",
        ) from exc


@router.put("/{product_id}", response_model=ProductResponse)
def edit_vendor_product(
    product_id: int,
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.VENDOR)),
):
    vendor = get_approved_vendor(db, current_user)

    try:
        return update_product(
            db, product_id, vendor.id, product_data
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product could not be updated because it conflicts with existing data",
        ) from exc


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_vendor_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.VENDOR)),
):
    vendor = get_approved_vendor(db, current_user)

    try:
        delete_product(db, product_id, vendor.id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product cannot be deleted while it is referenced by existing records",
        ) from exc
