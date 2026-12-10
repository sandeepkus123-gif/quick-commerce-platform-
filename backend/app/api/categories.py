
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.dependencies import require_roles
from app.db.dependencies import get_db
from app.models.enums import UserRole
from app.repositories.category_repository import get_all_categories
from app.schemas.category import CategoryCreate, CategoryResponse
from app.services.category_service import add_category
from app.services.category_service import update_category
from app.services.category_service import delete_category

router = APIRouter(prefix="/admin/categories", tags=["Admin Categories"])


@router.get(
    "",
    response_model=list[CategoryResponse],
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def list_admin_categories(db: Session = Depends(get_db)):
    """List categories for admin management."""
    return get_all_categories(db)


@router.post("", response_model=CategoryResponse)
def create_new_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN)),
):
    try:
        return add_category(
            db=db,
            name=category_data.name,
            description=category_data.description,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.put("/{category_id}", response_model=CategoryResponse)
def edit_category(
    category_id: int,
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN)),
):
    try:
        return update_category(
            db=db,
            category_id=category_id,
            name=category_data.name,
            description=category_data.description,
        )
    except ValueError as exc:
        status_code = 404 if str(exc) == "Category not found" else 409
        raise HTTPException(
            status_code=status_code,
            detail=str(exc),
        ) from exc


@router.delete("/{category_id}")
def remove_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(UserRole.ADMIN)),
):
    try:
        delete_category(db, category_id)
        return {"message": "Category deleted successfully"}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Category cannot be deleted while it is referenced by products",
        ) from exc
