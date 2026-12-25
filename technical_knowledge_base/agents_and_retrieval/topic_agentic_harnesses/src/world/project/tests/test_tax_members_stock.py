import unittest

from kiosk.basket import Basket
from kiosk.catalog import Catalog
from kiosk.members import Members
from kiosk.stock import NotEnough, Stock
from kiosk.tax import included_tax, tax_by_rate


class TestTax(unittest.TestCase):
    def test_included(self):
        self.assertEqual(included_tax(119, 19), 19)
        self.assertEqual(included_tax(107, 7), 7)

    def test_by_rate(self):
        basket = Basket(Catalog.load("data/products.csv"))
        basket.add("0107", 2)
        basket.add("0301")
        self.assertEqual(tax_by_rate(basket, {"0301": 28}), {7: 16, 19: 57})


class TestMembers(unittest.TestCase):
    def test_same_card(self):
        members = Members()
        members.earn("KM 12-345", 250)
        self.assertEqual(members.balance("km12345"), 2)

    def test_redeem(self):
        members = Members()
        members.earn("KM12345", 50000)
        self.assertEqual(members.redeem("KM12345", 320), 320)
        self.assertEqual(members.balance("KM12345"), 180)

    def test_too_few_points(self):
        members = Members()
        members.earn("KM12345", 9900)
        self.assertEqual(members.redeem("KM12345", 500), 0)
        self.assertEqual(members.balance("KM12345"), 99)


class TestStock(unittest.TestCase):
    def test_all_or_nothing(self):
        stock = Stock({"0101": 3, "0107": 1})
        with self.assertRaises(NotEnough):
            stock.take({"0101": 1, "0107": 2})
        self.assertEqual(stock.level("0101"), 3)

    def test_to_order(self):
        self.assertEqual(Stock({"0107": 4, "0101": 5}).to_order(), {"0107": 16})
