"""Normalize local comparison exports to FeedPage JSON without importing them.

The source field names below define simulated contracts. They do not describe
Blinkit or Zepto APIs. Use --source-kind simulated for these examples and keep
their output out of production. The source label goes to stderr so it stays
separate from platform names and the normalized JSON on stdout.
"""

import argparse
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import sys
from collections.abc import Mapping

from pydantic import BaseModel, Field, StrictBool, StrictInt, StrictStr

from refresh_comparison_prices import FeedPage, Offer


@dataclass(frozen=True)
class CatalogMatch:
    name: str
    unit: str


class ListingDetails(BaseModel):
    image_url: str | None = None
    product_url: str | None = None
    delivery_minutes: int | None = None
    discount_percentage: Decimal | None = None


class BlinkitListing(ListingDetails):
    listing_id: StrictStr
    title: StrictStr
    selling_price_paise: StrictInt = Field(gt=0, le=9_999_999_999)
    mrp_paise: StrictInt | None = Field(default=None, gt=0, le=9_999_999_999)
    in_stock: StrictBool


class BlinkitExport(BaseModel):
    items: list[BlinkitListing]


class ZeptoListing(ListingDetails):
    sku: StrictStr
    display_name: StrictStr
    sale_price_inr: StrictStr
    mrp_inr: StrictStr | None = None
    stock_state: StrictStr


class ZeptoExport(BaseModel):
    products: list[ZeptoListing]


def _offer(
    details: ListingDetails,
    catalog_map: Mapping[str, CatalogMatch],
    *,
    listing_id: str,
    platform: str,
    title: str,
    price: Decimal,
    original_price: Decimal | None,
    is_available: bool,
) -> Offer:
    match = catalog_map.get(listing_id)
    if match is None:
        raise ValueError(f"No catalog match for {platform} listing {listing_id!r}")
    offer = Offer(
        name=match.name,
        unit=match.unit,
        platform=platform,
        platform_product_name=title,
        price=price,
        original_price=original_price,
        is_available=is_available,
        **details.model_dump(include=set(ListingDetails.model_fields)),
    )
    if offer.original_price is not None and offer.original_price < offer.price:
        raise ValueError(f"Original price is lower than the sale price for {platform} listing {listing_id!r}")
    return offer


def normalize_blinkit(payload: dict, catalog_map: Mapping[str, CatalogMatch]) -> FeedPage:
    """Map the simulated Blinkit contract using integer paise and boolean stock."""
    listings = BlinkitExport.model_validate(payload).items
    return FeedPage(offers=[
        _offer(
            listing,
            catalog_map,
            listing_id=listing.listing_id,
            platform="Blinkit",
            title=listing.title,
            price=Decimal(listing.selling_price_paise).scaleb(-2),
            original_price=Decimal(listing.mrp_paise).scaleb(-2) if listing.mrp_paise is not None else None,
            is_available=listing.in_stock,
        )
        for listing in listings
    ])


def normalize_zepto(payload: dict, catalog_map: Mapping[str, CatalogMatch]) -> FeedPage:
    """Map the simulated Zepto contract using INR strings and explicit stock states."""
    listings = ZeptoExport.model_validate(payload).products
    stock_states = {"available": True, "unavailable": False}
    offers = []
    for listing in listings:
        stock_state = listing.stock_state.strip().casefold()
        if stock_state not in stock_states:
            raise ValueError(f"Unknown availability for Zepto listing {listing.sku!r}")
        try:
            price = Decimal(listing.sale_price_inr)
            original_price = Decimal(listing.mrp_inr) if listing.mrp_inr is not None else None
        except InvalidOperation as exc:
            raise ValueError(f"Invalid INR amount for Zepto listing {listing.sku!r}") from exc
        offers.append(
            _offer(
                listing,
                catalog_map,
                listing_id=listing.sku,
                platform="Zepto",
                title=listing.display_name,
                price=price,
                original_price=original_price,
                is_available=stock_states[stock_state],
            )
        )
    return FeedPage(offers=offers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    adapters = {"blinkit": normalize_blinkit, "zepto": normalize_zepto}
    parser.add_argument("provider", choices=adapters)
    parser.add_argument("source", type=Path, help="Local JSON export matching the selected adapter contract")
    parser.add_argument("catalog_map", type=Path, help='Local JSON mapping listing IDs to {"name": "...", "unit": "..."}')
    parser.add_argument("--source-kind", choices=("simulated", "authorized"), required=True)
    args = parser.parse_args()

    try:
        payload = json.loads(args.source.read_text(encoding="utf-8-sig"), parse_float=Decimal)
        mapping = json.loads(args.catalog_map.read_text(encoding="utf-8-sig"))
        if not isinstance(mapping, dict):
            raise ValueError("Catalog mapping must be a JSON object")
        catalog_map = {listing_id: CatalogMatch(**match) for listing_id, match in mapping.items()}
        feed = adapters[args.provider](payload, catalog_map)
    except (OSError, TypeError, ValueError) as exc:
        parser.exit(1, f"Normalization failed: {exc}\n")

    if args.source_kind == "simulated":
        print("SIMULATED SOURCE — normalized for demonstration only. Keep out of production.", file=sys.stderr)
    print(feed.model_dump_json(indent=2, exclude_none=True, exclude={"offers": {"__all__": {"product_id", "platform_id"}}}))


if __name__ == "__main__":
    main()
