import tempfile
import unittest
from datetime import datetime

from kiosk.basket import Basket
from kiosk.catalog import Catalog
from kiosk.journal import read_journal
from kiosk.members import Members
from kiosk.offers import MultiBuy, PercentOff
from kiosk.receipt import WIDTH, render
from kiosk.stock import NotEnough, Stock
from kiosk.till import Till, round_cash

NOON = datetime(2026, 3, 14, 12, 0)


class TestTill(unittest.TestCase):
    def setUp(self):
        self.catalog = Catalog.load("data/products.csv")
        self.stock = Stock({code: 10 for code in self.catalog.products})
        self.members = Members()

    def till(self, *offers, **more):
        return Till(self.catalog, self.stock, offers, self.members, **more)

    def basket(self, *items):
        basket = Basket(self.catalog)
        for code, n in items:
            basket.add(code, n)
        return basket

    def test_card_sale(self):
        sale = self.till().sell(self.basket(("0107", 2), ("0201", 1)), NOON)
        self.assertEqual((sale.total, sale.rounding, sale.change), (539, 0, 0))
        self.assertEqual(self.stock.level("0107"), 8)

    def test_cash_is_rounded(self):
        self.assertEqual([round_cash(c) for c in (537, 538, 542, 543)], [535, 540, 540, 545])
        sale = self.till().sell(self.basket(("0107", 2), ("0201", 1)), NOON, "cash", 1000)
        self.assertEqual((sale.total, sale.rounding, sale.change), (540, 1, 460))

    def test_too_little_cash_changes_nothing(self):
        with self.assertRaises(ValueError):
            self.till().sell(self.basket(("0201", 1)), NOON, "cash", 100)
        self.assertEqual(self.stock.level("0201"), 10)

    def test_empty_shelf_changes_nothing(self):
        self.members.earn("KM12345", 30000)
        with self.assertRaises(NotEnough):
            self.till().sell(self.basket(("0201", 11)), NOON, card="KM12345", redeem=True)
        self.assertEqual(self.members.balance("KM12345"), 300)

    def test_points(self):
        self.members.earn("KM12345", 20000)
        sale = self.till(PercentOff("Papers", "papers", 10)).sell(
            self.basket(("0304", 1), ("0101", 1)), NOON, card="KM12345", redeem=True)
        self.assertEqual((sale.redeemed, sale.total), (200, 320))
        self.assertEqual(self.members.balance("KM12345"), 2)

    def test_journal(self):
        with tempfile.NamedTemporaryFile("r", suffix=".log") as f:
            till = self.till(journal=f.name)
            till.sell(self.basket(("0107", 1)), NOON)
            till.refund({"0107": 1}, NOON)
            self.assertEqual([(e.number, e.kind, e.amount) for e in read_journal(f.name)],
                             [(1, "SALE", 195), (2, "REFUND", -195)])

    def test_receipt(self):
        sale = self.till(MultiBuy("3 for 2 snacks", "snacks", 3, 2)).sell(
            self.basket(("0201", 3), ("0107", 1)), NOON, "cash", 1000)
        text = render(sale)
        self.assertTrue(all(len(row) <= WIDTH for row in text.splitlines()))
        for row in ["3 x Salted peanuts          4.47", "3 for 2 snacks             -1.49",
                    "Deposit                     0.15", "TOTAL                       4.95",
                    "Change                      5.05", "incl. 7% tax                0.19"]:
            self.assertIn(row, text)
