"""The tests that the repository had on the day of the issue. All pass: nobody had tested two goods with a discount."""
import unittest
from basket import total
from prices import with_discount


class Before(unittest.TestCase):
    def test_empty(self): self.assertEqual(total({}), 0)
    def test_sum(self): self.assertEqual(total({"bread": 2, "milk": 1}), 750)
    def test_one_with_discount(self): self.assertEqual(total({"bread": 1}, 10), 288)
    def test_rounding(self): self.assertEqual(with_discount(110, 15), 94)


if __name__ == '__main__': unittest.main()
