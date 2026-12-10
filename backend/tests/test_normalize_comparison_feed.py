"""Offline tests using simulated records, never actual provider payloads."""

from contextlib import redirect_stderr, redirect_stdout
from decimal import Decimal
from io import StringIO
import json
import unittest
from unittest.mock import patch

from normalize_comparison_feed import CatalogMatch, main, normalize_blinkit, normalize_zepto
from refresh_comparison_prices import FeedPage


SIMULATED_BLINKIT = {
    "items": [
        {
            "listing_id": "sim-b-01",
            "title": "Amul Milk 500 ml",
            "selling_price_paise": 3415,
            "mrp_paise": 3600,
            "in_stock": True,
            "discount_percentage": "5.14",
            "image_url": "https://example.invalid/simulated-milk.png",
            "product_url": "https://example.invalid/simulated-listing",
            "delivery_minutes": 12,
        }
    ]
}
SIMULATED_ZEPTO = {
    "products": [
        {
            "sku": "sim-z-01",
            "display_name": "Amul Milk 0.5 L",
            "sale_price_inr": "32.10",
            "mrp_inr": "36.00",
            "stock_state": "unavailable",
        }
    ]
}
CATALOG_MAP = {
    "sim-b-01": CatalogMatch("Amul Milk 500ml", "500 ml"),
    "sim-z-01": CatalogMatch("Amul Milk 500ml", "500 ml"),
}


class NormalizeComparisonFeedTests(unittest.TestCase):
    def test_blinkit_maps_integer_paise_and_optional_details(self):
        feed = normalize_blinkit(SIMULATED_BLINKIT, CATALOG_MAP)
        self.assertIsInstance(feed, FeedPage)
        offer, = feed.offers
        self.assertEqual((offer.platform, offer.name, offer.unit), ("Blinkit", "Amul Milk 500ml", "500 ml"))
        self.assertEqual(offer.platform_product_name, "Amul Milk 500 ml")
        self.assertIsInstance(offer.price, Decimal)
        self.assertEqual((offer.price, offer.original_price), (Decimal("34.15"), Decimal("36.00")))
        self.assertTrue(offer.is_available)
        self.assertEqual(offer.discount_percentage, Decimal("5.14"))
        self.assertEqual(offer.image_url, "https://example.invalid/simulated-milk.png")
        self.assertEqual(offer.product_url, "https://example.invalid/simulated-listing")
        self.assertEqual(offer.delivery_minutes, 12)

    def test_zepto_preserves_inr_decimals_and_explicit_unavailability(self):
        offer, = normalize_zepto(SIMULATED_ZEPTO, CATALOG_MAP).offers
        self.assertEqual((offer.platform, offer.name, offer.unit), ("Zepto", "Amul Milk 500ml", "500 ml"))
        self.assertEqual(offer.platform_product_name, "Amul Milk 0.5 L")
        self.assertIsInstance(offer.price, Decimal)
        self.assertEqual((offer.price, offer.original_price), (Decimal("32.10"), Decimal("36.00")))
        self.assertFalse(offer.is_available)

    def test_missing_or_ambiguous_blinkit_stock_is_rejected(self):
        for ambiguous in (None, "unknown", "true", 1):
            with self.subTest(ambiguous=ambiguous):
                listing = dict(SIMULATED_BLINKIT["items"][0], in_stock=ambiguous)
                with self.assertRaisesRegex(ValueError, "in_stock"):
                    normalize_blinkit({"items": [listing]}, CATALOG_MAP)
        listing.pop("in_stock")
        with self.assertRaisesRegex(ValueError, "in_stock"):
            normalize_blinkit({"items": [listing]}, CATALOG_MAP)

    def test_missing_or_unknown_zepto_stock_is_rejected(self):
        listing = dict(SIMULATED_ZEPTO["products"][0], stock_state="unknown")
        with self.assertRaisesRegex(ValueError, "Unknown availability"):
            normalize_zepto({"products": [listing]}, CATALOG_MAP)
        listing.pop("stock_state")
        with self.assertRaisesRegex(ValueError, "stock_state"):
            normalize_zepto({"products": [listing]}, CATALOG_MAP)

    def test_unmapped_listings_are_rejected_for_both_providers(self):
        for adapter, source in ((normalize_blinkit, SIMULATED_BLINKIT), (normalize_zepto, SIMULATED_ZEPTO)):
            with self.subTest(adapter=adapter.__name__), self.assertRaisesRegex(ValueError, "No catalog match"):
                adapter(source, {})

    def test_noncontract_amounts_are_rejected(self):
        blinkit = dict(SIMULATED_BLINKIT["items"][0], selling_price_paise=34.15)
        with self.assertRaisesRegex(ValueError, "selling_price_paise"):
            normalize_blinkit({"items": [blinkit]}, CATALOG_MAP)
        for amount in (32.10, "not money", "0", "32.101", "NaN"):
            with self.subTest(amount=amount):
                zepto = dict(SIMULATED_ZEPTO["products"][0], sale_price_inr=amount)
                with self.assertRaises(ValueError):
                    normalize_zepto({"products": [zepto]}, CATALOG_MAP)

    def test_original_price_cannot_be_lower_than_sale_price(self):
        blinkit = dict(SIMULATED_BLINKIT["items"][0], mrp_paise=3000)
        with self.assertRaisesRegex(ValueError, "Original price is lower"):
            normalize_blinkit({"items": [blinkit]}, CATALOG_MAP)
        zepto = dict(SIMULATED_ZEPTO["products"][0], mrp_inr="30.00")
        with self.assertRaisesRegex(ValueError, "Original price is lower"):
            normalize_zepto({"products": [zepto]}, CATALOG_MAP)

    def test_cli_emits_feed_without_database_access_and_labels_simulation_separately(self):
        stdout, stderr = StringIO(), StringIO()
        sources = [
            json.dumps(SIMULATED_BLINKIT),
            json.dumps({"sim-b-01": {"name": "Amul Milk 500ml", "unit": "500 ml"}}),
        ]
        command = ["normalize_comparison_feed.py", "blinkit", "simulated.json", "catalog.json", "--source-kind", "simulated"]
        with (
            patch("sys.argv", command),
            patch("normalize_comparison_feed.Path.read_text", side_effect=sources),
            patch("refresh_comparison_prices.SessionLocal", side_effect=AssertionError("Database session requested")),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            main()

        output = stdout.getvalue()
        self.assertIn("SIMULATED SOURCE", stderr.getvalue())
        self.assertNotIn("simulated", json.loads(output)["offers"][0]["platform"].lower())
        self.assertNotIn("product_id", json.loads(output)["offers"][0])
        self.assertNotIn("platform_id", json.loads(output)["offers"][0])
        self.assertEqual(FeedPage.model_validate_json(output).offers[0].price, Decimal("34.15"))


if __name__ == "__main__":
    unittest.main()
