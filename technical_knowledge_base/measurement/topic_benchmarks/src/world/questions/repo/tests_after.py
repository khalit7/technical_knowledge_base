"""The tests that came with the repair. The model never sees them. The first fails before the repair (fail to pass), the rest must go on passing (pass to pass)."""
import unittest
from tests_before import Before


class After(unittest.TestCase):
    def test_two_with_discount(self): self.assertEqual(total({"bread": 1, "milk": 1}, 10), 387)
    def test_three_with_discount(self): self.assertEqual(total({"bread": 1, "milk": 2, "cheese": 1}, 50), 540)


from basket import total


if __name__ == '__main__': unittest.main()
