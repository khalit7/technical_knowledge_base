import tempfile
import unittest
from datetime import date, datetime

from kiosk.journal import (Entry, best_sellers, day_totals, parse_entry, read_journal,
                           write_entry)

TEXT = """# till 1
2026-03-14 09:12 #0041 SALE 2x0107,1x0230 7.10 cash
2026-03-14 09:20 #0042 REFUND 1x0107 -1.95 cash

2026-03-14 09:31 #0043 SALE 1x0301 2.80 card
2026-03-14 09:33 #0044 VOID #0043
2026-03-15 10:00 #0045 SALE 3x0201 4.47 card
"""


class TestJournal(unittest.TestCase):
    def read(self, text):
        with tempfile.NamedTemporaryFile("w", suffix=".log") as f:
            f.write(text)
            f.flush()
            return read_journal(f.name)

    def test_there_and_back(self):
        for line in TEXT.splitlines():
            if line and not line.startswith("#"):
                self.assertEqual(write_entry(parse_entry(line)), line)

    def test_void_is_gone(self):
        self.assertEqual([e.number for e in self.read(TEXT)], [41, 42, 45])

    def test_day_totals(self):
        self.assertEqual(day_totals(self.read(TEXT), date(2026, 3, 14)), {"cash": 515, "card": 0})

    def test_best_sellers(self):
        self.assertEqual(best_sellers(self.read(TEXT)), [("0201", 3), ("0107", 1), ("0230", 1)])

    def test_bad_line_is_named(self):
        with self.assertRaisesRegex(ValueError, "line 2"):
            self.read("# till 1\n2026-03-14 09:12 #0041 SALE 2x0107 much cash\n")

    def test_month(self):
        entries = read_journal("data/journal.log")
        self.assertEqual(day_totals(entries, date(2026, 3, 2)), {'cash': 3415, 'card': 7292})
