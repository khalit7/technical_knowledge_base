import tempfile
import unittest

from kiosk.catalog import Catalog

PRODUCTS = "data/products.csv"


class TestCatalog(unittest.TestCase):
    def setUp(self):
        self.catalog = Catalog.load(PRODUCTS)

    def test_load(self):
        juice = self.catalog.get("0107")
        self.assertEqual((juice.name, juice.price, juice.deposit), ("Apple juice 0.33 l", 180, 15))
        self.assertEqual(len(self.catalog.products), 16)

    def test_short_code(self):
        self.assertEqual(self.catalog.get(107).name, "Apple juice 0.33 l")

    def test_unknown_code(self):
        with self.assertRaises(KeyError):
            self.catalog.get("9999")

    def test_search(self):
        self.assertEqual([p.code for p in self.catalog.search("WATER still")], ["0101"])
        self.assertEqual([p.code for p in self.catalog.search("0.33")], ["0107", "0110"])

    def test_in_group(self):
        self.assertEqual(len(self.catalog.in_group("Papers")), 3)

    def test_bad_line_is_named(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv") as f:
            f.write("code,name,price,group,deposit\n1,A,1.00,home,\n2,B,cheap,home,\n")
            f.flush()
            with self.assertRaisesRegex(ValueError, "line 3"):
                Catalog.load(f.name)
