"""Load Task 1 demo offers or refresh offers from an authorized JSON feed."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import re
import time
from unicodedata import normalize
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen

from pydantic import BaseModel, Field
from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import Category, Platform, Product, ProductPrice, User, Vendor
from app.models.enums import UserRole, VendorStatus
from app.schemas.product_price import ProductPriceCreate


class Offer(ProductPriceCreate):
    product_id: int = 0
    platform_id: int = 0
    name: str = Field(min_length=1, max_length=200)
    unit: str = Field(min_length=1, max_length=50)
    platform: str = Field(min_length=1, max_length=100)
    image_url: str | None = Field(default=None, max_length=500)


class FeedPage(BaseModel):
    offers: list[Offer]
    next: str | None = None


def read_authorized_page(url):
    for attempt in range(3):
        try:
            with urlopen(url, timeout=15) as response:
                return FeedPage.model_validate_json(response.read())
        except HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            retry_after = error.headers.get("Retry-After", "")
            if retry_after and (not retry_after.isdecimal() or int(retry_after) > 60):
                raise
            time.sleep(int(retry_after) if retry_after else 2 ** attempt)
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def read_feed(source):
    origin = urlsplit(source)
    if origin.scheme != "https":
        page = FeedPage.model_validate_json(Path(source).read_bytes())
        if page.next:
            raise ValueError("File imports must contain the complete feed.")
        return page.offers

    offers = []
    visited = set()
    url = source
    while url:
        target = urlsplit(url)
        if (target.scheme, target.netloc) != (origin.scheme, origin.netloc):
            raise ValueError("Feed pagination must stay on the configured HTTPS origin.")
        if url in visited or len(visited) >= 100:
            raise ValueError("Feed exceeded the pagination limit or repeated a page.")
        visited.add(url)
        page = read_authorized_page(url)
        offers.extend(page.offers)
        url = urljoin(url, page.next) if page.next else None
    return offers


_UNIT_SCALE = {
    "ml": ("ml", 0),
    "l": ("ml", 3),
    "g": ("g", 0),
    "kg": ("g", 3),
}


def match_key(name, unit):
    name_key = "".join(char for char in normalize("NFKC", name).casefold() if char.isalnum())
    normalized_unit = normalize("NFKC", unit).casefold().strip()
    measurement = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?|\.[0-9]+)\s*(ml|l|g|kg)", normalized_unit)
    if measurement:
        amount, symbol = measurement.groups()
        base_unit, exponent = _UNIT_SCALE[symbol]
        # Construct the scaled decimal directly to avoid rounding during conversion.
        return name_key, (base_unit, Decimal(f"{amount}e{exponent}"))
    return name_key, "".join(char for char in normalized_unit if char.isalnum())


def demo_vendor(db):
    email = "comparison-demo@example.invalid"
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(
            email=email,
            full_name="Comparison demo",
            hashed_password="",
            is_active=False,
            role=UserRole.VENDOR,
        )
        db.add(user)
        db.flush()
    vendor = db.scalar(select(Vendor).where(Vendor.user_id == user.id))
    if vendor is None:
        vendor = Vendor(user_id=user.id, store_name="Comparison demo", status=VendorStatus.PENDING)
        db.add(vendor)
        db.flush()
    return vendor


def refresh_prices(db, offers, demo=False):
    vendor = demo_vendor(db) if demo else None
    catalog_query = select(Product).where(Product.is_active.is_(True)).order_by(Product.id)
    if vendor:
        catalog_query = catalog_query.where(Product.vendor_id == vendor.id)
        category = db.scalar(select(Category).where(Category.name == "Comparison demo"))
        if category is None:
            category = Category(name="Comparison demo")
            db.add(category)
            db.flush()
    catalog = {}
    for product in db.scalars(catalog_query.with_for_update()):
        catalog.setdefault(match_key(product.name, product.unit), []).append(product)
    platforms = {platform.name.casefold(): platform for platform in db.scalars(select(Platform))}
    seen = set()
    for offer in offers:
        if offer.original_price is not None and offer.original_price < offer.price:
            raise ValueError(f"Original price is lower than the offer price for {offer.name}.")
        key = match_key(offer.name, offer.unit)
        matches = catalog.get(key, [])
        if not matches and vendor:
            product = Product(
                vendor_id=vendor.id,
                category_id=category.id,
                name=offer.name,
                unit=offer.unit,
                image_url=offer.image_url,
                price=offer.price,
            )
            db.add(product)
            db.flush()
            matches = catalog[key] = [product]
        if len(matches) != 1:
            raise ValueError(f"Expected one catalog match for {offer.name} ({offer.unit}), found {len(matches)}.")
        product = matches[0]
        platform_key = f"{offer.platform} (demo)" if demo else offer.platform
        platform = platforms.get(platform_key.casefold())
        if platform is None:
            platform = Platform(name=platform_key)
            db.add(platform)
            db.flush()
            platforms[platform_key.casefold()] = platform
        pair = (product.id, platform.id)
        if pair in seen:
            raise ValueError(f"Duplicate offer for {offer.name} on {offer.platform}.")
        seen.add(pair)
        if offer.image_url and not product.image_url:
            product.image_url = offer.image_url
        latest = db.scalar(
            select(ProductPrice)
            .where(ProductPrice.product_id == product.id, ProductPrice.platform_id == platform.id)
            .order_by(ProductPrice.last_updated.desc(), ProductPrice.id.desc())
            .limit(1)
        )
        if latest is None:
            latest = ProductPrice(product_id=product.id, platform_id=platform.id)
            db.add(latest)
        for field in ("platform_product_name", "price", "original_price", "discount_percentage",
                      "is_available", "product_url", "delivery_minutes"):
            setattr(latest, field, getattr(offer, field))
        latest.last_updated = datetime.now(timezone.utc)
    return len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true")
    source.add_argument("--source", help="Authorized HTTPS JSON feed or local JSON export")
    args = parser.parse_args()
    path = Path(__file__).with_name("comparison_demo.json") if args.demo else args.source
    try:
        offers = read_feed(str(path))
        with SessionLocal.begin() as db:
            count = refresh_prices(db, offers, demo=args.demo)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Price refresh failed ({type(error).__name__}). {error}\n")
    print(f"Refreshed {count} platform offers.")


if __name__ == "__main__":
    main()
