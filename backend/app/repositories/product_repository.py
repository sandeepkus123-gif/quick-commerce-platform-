
from sqlalchemy import select,or_
from sqlalchemy.orm import Session

from app.models.product import Product


def get_product_by_id(db: Session, product_id: int) -> Product | None:
    """Find a product by ID."""

    statement = select(Product).where(Product.id == product_id)

    return db.scalar(statement)


def get_all_products(db: Session, *, include_inactive: bool = False) -> list[Product]:
    """Fetch products in name order, with active products only by default."""

    statement = select(Product).order_by(Product.name)
    if not include_inactive:
        statement = statement.where(Product.is_active.is_(True))

    return list(db.scalars(statement).all())


def get_products_by_vendor(
    db: Session,
    vendor_id: int,
) -> list[Product]:
    """Fetch active products belonging to a vendor."""

    statement = (
        select(Product)
        .where(
            Product.vendor_id == vendor_id,
            Product.is_active.is_(True),
        )
        .order_by(Product.name)
    )

    return list(db.scalars(statement).all())


def create_product(
    db: Session,
    vendor_id: int,
    category_id: int,
    name: str,
    unit: str,
    price,
    brand: str | None = None,
    description: str | None = None,
    image_url: str | None = None,
) -> Product:
    """Create and save a vendor product."""

    product = Product(
        vendor_id=vendor_id,
        category_id=category_id,
        name=name,
        unit=unit,
        price=price,
        brand=brand,
        description=description,
        image_url=image_url,
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return product


def search_products_by_name(
    db: Session,
    search_query: str,
) -> list[Product]:
    """Search active products by name or brand."""

    statement = (
        select(Product)
        .where(
            Product.is_active.is_(True),
            or_(
                Product.name.ilike(f"%{search_query}%"),
                Product.brand.ilike(f"%{search_query}%"),
            ),
        )
        .order_by(Product.name)
    )

    return list(db.scalars(statement).all())
