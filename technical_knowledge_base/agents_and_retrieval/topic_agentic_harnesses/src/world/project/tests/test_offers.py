import unittest

from kiosk.basket import Basket
from kiosk.catalog import Catalog
from kiosk.offers import Bundle, MultiBuy, PercentOff, discounts


class TestOffers(unittest.TestCase):
    def basket(self, **counts):
        basket = Basket(Catalog.load("data/products.csv"))
        for code, n in counts.items():
            basket.add(code.strip("p"), n)
        return basket

    def test_percent_off(self):
        found = discounts(self.basket(p0301=2, p0107=1), [PercentOff("Papers", "papers", 10)])
        self.assertEqual(found, [("Papers", {"0301": 56})])

    def test_multi_buy_cheapest_free(self):
        found = discounts(self.basket(p0201=1, p0204=1, p0210=1), [MultiBuy("3 for 2", "snacks", 3, 2)])
        self.assertEqual(found, [("3 for 2", {"0201": 149})])

    def test_multi_buy_needs_a_full_set(self):
        self.assertEqual(discounts(self.basket(p0201=2), [MultiBuy("3 for 2", "snacks", 3, 2)]), [])

    def test_bundle(self):
        found = discounts(self.basket(p0115=2, p0230=1), [Bundle("Breakfast", ["0115", "0230"], 450)])
        self.assertEqual(found, [("Breakfast", {"0115": 90})])

    def test_no_unit_twice(self):
        offers = [Bundle("Breakfast", ["0115", "0230"], 450), PercentOff("Snacks", "snacks", 10)]
        found = discounts(self.basket(p0115=1, p0230=2), offers)
        self.assertEqual(found, [("Breakfast", {"0115": 90}), ("Snacks", {"0230": 32})])
