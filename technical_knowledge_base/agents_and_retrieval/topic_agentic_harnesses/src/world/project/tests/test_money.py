import unittest

from kiosk.money import divide, format_money, parse_money, percent_of, share_out


class TestMoney(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_money("3.50"), 350)
        self.assertEqual(parse_money("12"), 1200)
        self.assertEqual(parse_money("-0.05"), -5)

    def test_parse_refuses(self):
        for text in ["", "3.5", "three", "1.234", "3,50"]:
            with self.assertRaises(ValueError):
                parse_money(text)

    def test_format(self):
        self.assertEqual(format_money(350), "3.50")
        self.assertEqual(format_money(1205), "12.05")

    def test_format_below_zero(self):
        self.assertEqual(format_money(-5), "-0.05")
        self.assertEqual(format_money(-250), "-2.50")

    def test_divide(self):
        self.assertEqual(divide(5, 2), 3)
        self.assertEqual(divide(-5, 2), -3)
        self.assertEqual(divide(4, 3), 1)

    def test_percent(self):
        self.assertEqual(percent_of(350, 20), 70)
        self.assertEqual(percent_of(99, 50), 50)

    def test_share_out(self):
        self.assertEqual(share_out(100, [1, 1, 1]), [34, 33, 33])
        self.assertEqual(share_out(10, [0, 0]), [0, 0])
