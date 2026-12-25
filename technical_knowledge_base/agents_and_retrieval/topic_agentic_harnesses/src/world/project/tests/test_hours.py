import unittest
from datetime import datetime

from kiosk.hours import is_open, next_opening, parse_hours

HOURS = parse_hours("Mon-Fri 08:00-18:00; Sat 09:00-13:00")


class TestHours(unittest.TestCase):
    def test_open(self):
        self.assertTrue(is_open(HOURS, datetime(2026, 3, 13, 8, 0)))        # Friday
        self.assertFalse(is_open(HOURS, datetime(2026, 3, 13, 18, 0)))
        self.assertFalse(is_open(HOURS, datetime(2026, 3, 15, 10, 0)))      # Sunday

    def test_next_opening(self):
        self.assertEqual(next_opening(HOURS, datetime(2026, 3, 14, 13, 0)), datetime(2026, 3, 16, 8, 0))
        self.assertEqual(next_opening(HOURS, datetime(2026, 3, 13, 7, 0)), datetime(2026, 3, 13, 8, 0))

    def test_wrap_around(self):
        hours = parse_hours("Sat-Mon 10:00-12:00")
        self.assertEqual(sorted(hours), [0, 5, 6])

    def test_never(self):
        self.assertIsNone(next_opening({}, datetime(2026, 3, 14, 13, 0)))
