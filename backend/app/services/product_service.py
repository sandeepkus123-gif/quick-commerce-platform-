
from sqlalchemy.orm import Session

from app.models.product import Product
from app.repositories.category_repository import get_category_by_id
from app.repositories.product_repository import (
    create_product,
    get_product_by_id,
)
from app.repositories.product_repository import (
    get_all_products,
    get_product_by_id,
)
from sqlalchemy import select


def add_product(
    db: Session,
    vendor_id: int,
    product_data,
) -> Product:
    """Create a product for the logged-in vendor."""

    if get_category_by_id(db, product_data.category_id) is None:
        raise ValueError("Category not found")

    return create_product(
        db=db,
        vendor_id=vendor_id,
        category_id=product_data.category_id,
        name=product_data.name,
        brand=product_data.brand,
        description=product_data.description,
        unit=product_data.unit,
        image_url=product_data.image_url,
        price=product_data.price,
    )


def update_product(
    db: Session,
    product_id: int,
    vendor_id: int,
    product_data,
) -> Product:
    """Update a product owned by the vendor."""

    product = get_product_by_id(db, product_id)

    if not product or product.vendor_id != vendor_id:
        raise ValueError("Product not found")

    if get_category_by_id(db, product_data.category_id) is None:
        raise ValueError("Category not found")

    for field, value in product_data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    return product


def delete_product(
    db: Session,
    product_id: int,
    vendor_id: int,
) -> None:
    """Delete a product owned by the vendor."""

    product = get_product_by_id(db, product_id)

    if not product or product.vendor_id != vendor_id:
        raise ValueError("Product not found")

    db.delete(product)
    db.commit()



def list_products(db: Session):
    """Return all available active products."""

    products = get_all_products(db)

    return [
        product for product in products
        if product.is_active
    ]


def get_product_details(
    db: Session,
    product_id: int,
) -> Product:
    """Return details of a single active product."""

    product = get_product_by_id(db, product_id)

    if not product or not product.is_active:
        raise ValueError("Product not found")

    return product



def search_products(
    db: Session,
    search: str | None = None,
    category_id: int | None = None,
):
    """Search active products by name and category."""

    statement = select(Product).where(Product.is_active.is_(True))

    if search:
        statement = statement.where(
            Product.name.ilike(f"%{search}%")
        )

    if category_id is not None:
        statement = statement.where(
            Product.category_id == category_id
        )

    return list(db.scalars(statement).all())
