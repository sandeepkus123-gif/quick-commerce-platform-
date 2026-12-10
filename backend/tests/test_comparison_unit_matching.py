import unittest

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import Product, ProductPrice
from refresh_comparison_prices import Offer, match_key, refresh_prices


class UnitMatchingTests(unittest.TestCase):
    def test_equivalent_units(self):
        for first, second in (
            ("500 ml", "500ml"),
            ("500 ml", "0.5 L"),
            ("1000 g", "1 kg"),
            ("1 L", "1000 ml"),
            ("250 ml", ".250 L"),
            ("１．５ Ｌ", "1500 ml"),
        ):
            with self.subTest(first=first, second=second):
                self.assertEqual(match_key("Milk", first), match_key("Milk", second))

    def test_distinct_quantities_do_not_match(self):
        for first, second in (
            ("0.5 L", "5 L"),
            ("500 ml", "0.501 L"),
            ("1 kg", "1001 g"),
            ("1 L", "1 kg"),
            ("500 g", "500 ml"),
            ("2×500 ml", "2500 ml"),
            ("6-pack", "12-pack"),
        ):
            with self.subTest(first=first, second=second):
                self.assertNotEqual(match_key("Milk", first), match_key("Milk", second))

    def test_name_and_legacy_unit_normalization(self):
        self.assertEqual(match_key("A-MUL Milk", "6-pack"), match_key("Amul milk", "6 PACK"))
        self.assertNotEqual(match_key("Amul Milk", "0.5 L"), match_key("Other Milk", "500 ml"))

    def test_importer_reuses_catalog_product_for_equivalent_units(self):
        offers = [
            Offer(
                name="Amul Milk",
                unit=unit,
                platform=platform,
                platform_product_name=f"Amul Milk {unit}",
                price="32",
            )
            for unit, platform in (("500 ml", "Blinkit"), ("0.5 L", "Zepto"))
        ]
        engine = create_engine("sqlite:///:memory:")
        try:
            Base.metadata.create_all(engine)
            with Session(engine) as db, db.begin():
                refresh_prices(db, offers[:1], demo=True)
            with Session(engine) as db, db.begin():
                self.assertEqual(refresh_prices(db, offers[1:]), 1)
                db.flush()
                self.assertEqual(db.scalar(select(func.count(Product.id))), 1)
                self.assertEqual(db.scalar(select(func.count(ProductPrice.id))), 2)
                self.assertEqual(db.scalar(select(func.count(ProductPrice.product_id.distinct()))), 1)
        finally:
            engine.dispose()
