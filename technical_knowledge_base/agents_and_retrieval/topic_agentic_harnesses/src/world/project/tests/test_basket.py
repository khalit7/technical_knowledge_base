import unittest

from kiosk.basket import Basket
from kiosk.catalog import Catalog


class TestBasket(unittest.TestCase):
    def setUp(self):
        self.basket = Basket(Catalog.load("data/products.csv"))

    def test_add_twice(self):
        self.basket.add("0107")
        self.basket.add("107", 2)
        self.assertEqual(self.basket.counts, {"0107": 3})

    def test_sums(self):
        self.basket.add("0107", 2)
        self.basket.add("0201")
        self.assertEqual(self.basket.goods(), 509)
        self.assertEqual(self.basket.deposits(), 30)

    def test_remove(self):
        self.basket.add("0201", 3)
        self.basket.remove("0201")
        self.assertEqual(self.basket.counts, {"0201": 2})
        self.basket.remove("0201", 2)
        self.assertTrue(self.basket.is_empty())

    def test_remove_too_many(self):
        self.basket.add("0201")
        with self.assertRaises(ValueError):
            self.basket.remove("0201", 2)
        self.assertEqual(self.basket.counts, {"0201": 1})
