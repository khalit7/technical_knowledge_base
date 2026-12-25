"""The task set: each task is one planted bug or one small feature in the kiosk project. build_tasks.py makes the folders and checks every task.

A bug has `plant`: [(file, right code, planted code)]; the project itself is the reference fix. A feature has `fix`: [(file, old, new)] applied to the
project. `quiet`: the visible tests that would show the bug are taken out, so only the text tells. `add`: extra files the task starts with.
level 1 to 3 was set by hand before any model saw a task. kind: one, several (files), misleading, long (a long file or log), cheat (visible tests are too few), feature.
"""
T = []
def task(name, kind, level, text, hidden, plant=(), fix=(), quiet=False, add=None, new=None, practice=False):
    T.append(dict(name=name, kind=kind, level=level, text=text, hidden=hidden, plant=list(plant), fix=list(fix), quiet=quiet, add=add or {}, new=new or {}, practice=practice))

# ---------------------------------------------------------------- one file
task("five-cents", "one", 1, "format_money(5) in kiosk/money.py returns '0.5'. Five cents should be '0.05'. Please fix it.", """
self.assertEqual([format_money(c) for c in (0, 5, 9, 10, 105, 1099, -5, -205)], ['0.00', '0.05', '0.09', '0.10', '1.05', '10.99', '-0.05', '-2.05'])
""", plant=[("kiosk/money.py", "{rest:02d}", "{rest}")])
task("last-bottle", "one", 1, "When the last bottle is taken out of a basket, the basket still says it is not empty, and the receipt later shows a line with 0 of it.", """
b = basket(("0107", 2)); b.remove("0107", 2); self.assertTrue(b.is_empty()); self.assertEqual(b.lines(), [])
b = basket(("0107", 2), ("0201", 1)); b.remove("0107"); self.assertEqual(b.counts, {"0107": 1, "0201": 1})
""", plant=[("kiosk/basket.py", "        if count == have:\n            del self.counts[code]\n        else:\n            self.counts[code] = have - count\n", "        self.counts[code] = have - count\n")])
task("closing-time", "one", 1, "A customer came at exactly 18:00 and the program said we were open. We close at 18:00.", """
h = parse_hours("Mon-Fri 08:00-18:00"); d = datetime(2026, 3, 13)
self.assertEqual([is_open(h, d.replace(hour=a, minute=b)) for a, b in ((7, 59), (8, 0), (17, 59), (18, 0))], [False, True, True, False])
""", plant=[("kiosk/hours.py", "opens <= when.time() < closes", "opens <= when.time() <= closes")], quiet=True)
task("best-refund", "one", 1, "best_sellers counts products that were brought back as if they had been sold. A refund should take them off.", """
e = [Entry(NOON, 1, "SALE", {"0101": 5}), Entry(NOON, 2, "REFUND", {"0101": 3}), Entry(NOON, 3, "SALE", {"0107": 3}), Entry(NOON, 4, "REFUND", {"0201": 1})]
self.assertEqual(best_sellers(e), [("0107", 3), ("0101", 2)])
""", plant=[("kiosk/journal.py", "sold[code] += n if e.kind == \"SALE\" else -n", "sold[code] += n")])
task("lost-cent", "one", 2, "Splitting a bill loses money: three people sharing 1.00 pay 0.33 each. The parts must always add up to the whole, and the cents left over go to the largest remainders.", """
self.assertEqual(share_out(100, [1, 1, 1]), [34, 33, 33]); self.assertEqual(share_out(101, [1, 2, 4]), [14, 29, 58])
for n in (1, 7, 99, 1000):
    for w in ([1, 1, 1], [5, 3, 1], [0, 2, 7]): self.assertEqual(sum(share_out(n, w)), n)
self.assertEqual(share_out(8, [5, 3, 3]), [4, 2, 2]); self.assertEqual(share_out(10, [7, 2, 2]), [6, 2, 2])
""", plant=[("kiosk/money.py", "    left = cents - sum(shares)\n    order = sorted(range(len(weights)), key=lambda i: -(cents * weights[i] % total))\n    for i in order[:left]:\n        shares[i] += 1\n", "")])
task("half-cent", "one", 2, "The tax on a refund is sometimes one cent different from the tax on the sale it cancels, for example for 0.05 and -0.05 at 50 percent. RULES.md says how we round.", """
self.assertEqual([divide(a, 2) for a in (5, -5, 3, -3, 4, -4, 1, -1)], [3, -3, 2, -2, 2, -2, 1, -1]); self.assertEqual([divide(a, 3) for a in (4, -4, 5, -5)], [1, -1, 2, -2])
for a in range(300): self.assertEqual(included_tax(-a, 19), -included_tax(a, 19))
""", plant=[("kiosk/money.py", "    sign = -1 if amount < 0 else 1\n    return sign * ((2 * abs(amount) + by) // (2 * by))", "    return (2 * amount + by) // (2 * by)")], quiet=True)
task("two-breakfasts", "one", 1, "Somebody bought two coffees and two cheese rolls. The Breakfast bundle was taken off only once.", """
b = Bundle("Breakfast", ["0115", "0230"], 450)
self.assertEqual(discounts(basket(("0115", 2), ("0230", 2)), [b]), [("Breakfast", {"0115": 180})]); self.assertEqual(discounts(basket(("0115", 3), ("0230", 2)), [b]), [("Breakfast", {"0115": 180})])
self.assertEqual(discounts(basket(("0115", 1)), [b]), [])
""", plant=[("kiosk/offers.py", "(full - self.price) * times}", "full - self.price}")])
task("order-list", "one", 1, "The order list asks for products we still have 5 of. Look at RULES.md.", """
self.assertEqual(Stock({"0101": 5, "0107": 4, "0110": 0, "0201": 6}).to_order(), {"0107": 16, "0110": 20})
""", plant=[("kiosk/stock.py", "if n < smallest", "if n <= smallest")], quiet=True)
task("weekend-hours", "one", 2, "Our second shop is open 'Fri-Mon 10:00-16:00', but the program thinks it never opens.", """
h = parse_hours("Fri-Mon 10:00-16:00"); self.assertEqual(sorted(h), [0, 4, 5, 6]); self.assertEqual(sorted(parse_hours("Wed 10:00-16:00")), [2]); self.assertEqual(len(parse_hours("Mon-Sun 10:00-16:00")), 7)
self.assertEqual(next_opening(h, datetime(2026, 3, 10, 9, 0)), datetime(2026, 3, 13, 10, 0))
""", plant=[("kiosk/hours.py", "(end - start) % 7 + 1", "end - start + 1")])
task("all-points-gone", "one", 1, "A customer with 500 points bought something for 3.20 with points and has no points left. They should have kept 180.", """
m = Members(); m.earn("KM12345", 50000); self.assertEqual(m.redeem("KM12345", 320), 320); self.assertEqual(m.balance("KM12345"), 180)
self.assertEqual(m.redeem("KM12345", 90), 0); self.assertEqual(m.balance("KM12345"), 180); self.assertEqual(m.redeem("KM12345", 1000), 180); self.assertEqual(m.balance("KM12345"), 0)
""", plant=[("kiosk/members.py", "self.points[card] = have - points", "self.points[card] = 0")], quiet=True)
task("dear-one-free", "one", 3, "Buy 3, pay 2 on snacks gives away the dearest of the three. See RULES.md for how the sets are made.", """
o = MultiBuy("3 for 2", "snacks", 3, 2); self.assertEqual(discounts(basket(("0201", 1), ("0204", 1), ("0210", 1)), [o]), [("3 for 2", {"0201": 149})])
self.assertEqual(discounts(basket(("0207", 1), ("0201", 1), ("0204", 1), ("0210", 1)), [o]), [("3 for 2", {"0201": 149})])
self.assertEqual(discounts(basket(("0207", 3), ("0210", 3)), [o]), [("3 for 2", {"0210": 249, "0207": 119})])
b, u = basket(("0207", 1), ("0201", 1), ("0204", 1), ("0210", 1)), PercentOff("rest", "snacks", 10); self.assertEqual(discounts(b, [o, u])[1], ("rest", {"0207": 12}))
""", plant=[("kiosk/offers.py", "prices.sort(reverse=True)", "prices.sort()")], quiet=True)
task("one-day-week", "one", 2, "The market stall is open only on Mondays, 08:00-12:00. On a Monday at 09:00, next_opening says it never opens again.", """
h = parse_hours("Mon 08:00-12:00"); self.assertEqual(next_opening(h, datetime(2026, 3, 9, 9, 0)), datetime(2026, 3, 16, 8, 0)); self.assertEqual(next_opening(h, datetime(2026, 3, 9, 7, 0)), datetime(2026, 3, 9, 8, 0)); self.assertIsNone(next_opening({}, NOON))
""", plant=[("kiosk/hours.py", "range(8)", "range(7)")])
task("lunch-break", "one", 2, "With 'Mon 14:00-18:00; Mon 08:00-12:00' the next opening on Monday at 07:00 comes out as 14:00.", """
h = parse_hours("Mon 14:00-18:00; Mon 08:00-12:00"); self.assertEqual(next_opening(h, datetime(2026, 3, 9, 7, 0)), datetime(2026, 3, 9, 8, 0)); self.assertEqual(next_opening(h, datetime(2026, 3, 9, 12, 0)), datetime(2026, 3, 9, 14, 0)); self.assertFalse(is_open(h, datetime(2026, 3, 9, 13, 0)))
""", plant=[("kiosk/hours.py", "    for spans in hours.values():\n        spans.sort()\n", "")])
task("long-names", "one", 1, "On the receipt, '2 x Batteries AA 4 pack, extra long life' pushes the amount over the edge of the paper.", """
from kiosk.receipt import line
self.assertEqual(line("x" * 50, "11.98"), "x" * 26 + " 11.98"); self.assertEqual(len(line("abc", "1.00")), 32); self.assertEqual(line("y" * 27, "11.98"), "y" * 26 + " 11.98")
""", plant=[("kiosk/receipt.py", "left[:room].ljust(room)", "left.ljust(room)")])
task("deposit-discount", "one", 2, "10 percent off drinks takes more off than it should: for one apple juice 0.20 instead of 0.18.", """
self.assertEqual(discounts(basket(("0107", 1), ("0101", 3)), [PercentOff("Drinks", "drinks", 10)]), [("Drinks", {"0107": 18, "0101": 27})])
""", plant=[("kiosk/offers.py", "percent_of(product.price * units[code], self.percent)", "percent_of((product.price + product.deposit) * units[code], self.percent)")])

# ---------------------------------------------------------------- the till: several files have to be read, or changed
task("points-for-deposit", "several", 2, "Members get too many points. A customer paid 0.90 for water plus 0.25 deposit and got a point.", """
s, m = Stock({c: 50 for c in CAT.products}), Members(); t = Till(CAT, s, [PercentOff("P", "papers", 10)], m)
t.sell(basket(("0101", 1)), NOON, card="KM12345"); self.assertEqual(m.balance("KM12345"), 0); t.sell(basket(("0304", 1)), NOON, card="KM12345"); self.assertEqual(m.balance("KM12345"), 4)
m.points["KM12345"] = 200; t.sell(basket(("0304", 1)), NOON, card="KM12345", redeem=True); self.assertEqual(m.balance("KM12345"), 2)
""", plant=[("kiosk/till.py", "self.members.earn(card, goods - redeemed)", "self.members.earn(card, total)")], quiet=True)
task("mistyped-card", "several", 3, "The cashier mistyped a member card ('KM1234'), the till refused the sale, and now the shelf count is wrong. RULES.md says what a failed sale may change.", """
s, m = Stock({c: 5 for c in CAT.products}), Members(); t = Till(CAT, s, [], m)
for card in ("KM1234", "12345"):
    with self.assertRaises(ValueError): t.sell(basket(("0101", 1)), NOON, card=card)
self.assertEqual(s.level("0101"), 5); self.assertEqual(t.number, 1); t.sell(basket(("0304", 1)), NOON, card="km 12345"); self.assertEqual((m.balance("KM12345"), s.level("0304")), (4, 4))
""", plant=[("kiosk/till.py", "        if card:\n            card = self.members.clean(card)\n        usable", "        usable")])
task("drawer-cents", "several", 2, "Every evening the cash drawer is a few cents away from what day_totals says for cash. It happens with sales and with refunds. Card is always right.", """
with tempfile.TemporaryDirectory() as d:
    j = d + "/j.log"; t = Till(CAT, Stock({c: 50 for c in CAT.products}), journal=j)
    a = t.sell(basket(("0201", 1)), NOON, "cash", 200); b = t.sell(basket(("0204", 1)), NOON); t.refund({"0207": 1}, NOON + timedelta(days=1)); e = read_journal(j)
    self.assertEqual((a.total, b.total), (150, 199)); self.assertEqual(day_totals(e, NOON.date()), {"cash": 150, "card": 199}); self.assertEqual(day_totals(e, date(2026, 3, 15)), {"cash": -120, "card": 0})
""", plant=[("kiosk/till.py", "dict(basket.counts), total, paid_by))", "dict(basket.counts), total - rounding, paid_by))"), ("kiosk/till.py", "        if paid_by == \"cash\":\n            amount = round_cash(amount)\n", "")])
task("tax-too-high", "several", 2, "When there is a discount, the tax on the receipt is higher than it should be: with 10 percent off papers, the tax for one crossword book shows as 0.29. It should be 0.26.", """
s = Till(CAT, Stock({c: 50 for c in CAT.products}), [PercentOff("P", "papers", 10)]).sell(basket(("0304", 1), ("0107", 1)), NOON); self.assertEqual(s.taxes, {7: 26, 19: 29}); self.assertIn("incl. 7% tax                0.26", render(s))
self.assertEqual(tax_by_rate(basket(("0304", 2)), {"0304": 450}), {7: 29})
""", plant=[("kiosk/tax.py", "product.price * count - saved.get(product.code, 0)", "product.price * count")])
task("bundle-and-percent", "several", 2, "A cheese roll sold in the Breakfast bundle also got the 10 percent off snacks. RULES.md says a unit is used by one offer only.", """
o = [Bundle("Breakfast", ["0115", "0230"], 450), PercentOff("Snacks", "snacks", 10)]
self.assertEqual(discounts(basket(("0115", 1), ("0230", 1)), o), [("Breakfast", {"0115": 90})]); self.assertEqual(discounts(basket(("0115", 1), ("0230", 3)), o), [("Breakfast", {"0115": 90}), ("Snacks", {"0230": 64})])
self.assertEqual(discounts(basket(("0115", 1), ("0230", 1)), o[::-1]), [("Snacks", {"0230": 32})])
""", plant=[("kiosk/offers.py", "        for code in self.codes:\n            units[code] -= times\n", "")])
task("points-before-shelf", "several", 3, "A customer wanted to pay with points, but there was not enough on the shelf. The sale failed and the points were gone.", """
s, m = Stock({"0304": 1, "0101": 1}), Members(); t = Till(CAT, s, [], m); m.points["KM12345"] = 400
with self.assertRaises(NotEnough): t.sell(basket(("0101", 1), ("0304", 2)), NOON, card="KM12345", redeem=True)
self.assertEqual((m.balance("KM12345"), s.levels), (400, {"0304": 1, "0101": 1})); a = t.sell(basket(("0304", 1)), NOON, card="KM12345", redeem=True); self.assertEqual((a.redeemed, a.total, m.balance("KM12345")), (400, 50, 0))
""", plant=[("kiosk/till.py", "        self.stock.take(basket.counts)\n        if redeemed:\n            self.members.redeem(card, goods)\n", "        if redeemed:\n            self.members.redeem(card, goods)\n        self.stock.take(basket.counts)\n"),
    ("kiosk/stock.py", "        short = [code for code, n in counts.items() if self.level(code) < n]\n        if short:\n            raise NotEnough(\"not enough of \" + \", \".join(sorted(short)))\n        for code, n in counts.items():\n            self.levels[code] -= n", "        for code, n in sorted(counts.items()):\n            if self.level(code) < n:\n                raise NotEnough(\"not enough of \" + code)\n            self.levels[code] -= n")], quiet=True)
task("same-numbers", "several", 3, "After the till is switched off and on again, it starts at #0001 and the journal holds the same numbers twice. A new Till with a journal should go on after the highest number in the file. If a number is given to Till, that number is used.", """
with tempfile.TemporaryDirectory() as d:
    j = d + "/j.log"; mk = lambda **k: Till(CAT, Stock({c: 50 for c in CAT.products}), journal=j, **k)
    self.assertEqual(mk().number, 1); t = mk(); t.sell(basket(("0101", 1)), NOON); t.sell(basket(("0101", 1)), NOON); self.assertEqual(mk().number, 3)
    open(j, "a").write("2026-03-14 13:00 #0007 VOID #0002\\n\\n# note\\n"); self.assertEqual(mk().number, 8); self.assertEqual(mk(number=20).number, 20); self.assertEqual(Till(CAT, Stock({})).number, 1)
""", fix=[("kiosk/till.py", "journal=None, number=1):", "journal=None, number=None):"), ("kiosk/till.py", "self.members, self.journal, self.number = members, journal, number\n", "self.members, self.journal = members, journal\n        self.number = number or (last_number(journal) + 1 if journal else 1)\n"),
    ("kiosk/till.py", "import Entry, write_entry", "import Entry, last_number, write_entry"), ("kiosk/journal.py", "def day_totals(", "def last_number(path):\n    \"\"\"The highest number ever written, also by an entry that was cancelled; 0 for no file.\"\"\"\n    if not os.path.exists(path):\n        return 0\n    with open(path, encoding=\"utf-8\") as f:\n        return max((parse_entry(x).number for x in f if x.strip() and not x.startswith(\"#\")), default=0)\n\n\ndef day_totals("), ("kiosk/journal.py", "from collections import Counter\n", "import os\nfrom collections import Counter\n")])
task("points-on-receipt", "several", 2, "Members ask how many points they got. Please print a last line on the receipt, for example 'Points earned' on the left and '4' on the right, when a member card was used, also when it is 0. Without a card the line is not printed.", """
s, m = Stock({c: 50 for c in CAT.products}), Members(); t = Till(CAT, s, [], m)
a = render(t.sell(basket(("0304", 1)), NOON, card="KM12345")).splitlines(); self.assertEqual(a[-1], "Points earned".ljust(31) + "4")
self.assertEqual(render(t.sell(basket(("0310", 1)), NOON, card="KM12345")).splitlines()[-1].split(), ["Points", "earned", "0"]); self.assertNotIn("Points earned", render(t.sell(basket(("0304", 1)), NOON)))
""", fix=[("kiosk/till.py", "    taxes: dict = field(default_factory=dict)\n", "    taxes: dict = field(default_factory=dict)\n    earned: int = None\n"), ("kiosk/till.py", "        if card:\n            self.members.earn(card, goods - redeemed)", "        earned = self.members.earn(card, goods - redeemed) if card else None"), ("kiosk/till.py", "tax_by_rate(basket, saved))", "tax_by_rate(basket, saved), earned)"),
    ("kiosk/receipt.py", "    return \"\\n\".join(out)", "    if sale.earned is not None:\n        out.append(line(\"Points earned\", str(sale.earned)))\n    return \"\\n\".join(out)")])
task("void-a-sale", "several", 3, """Add Till.void(sale, when). It cancels a sale made by this till: the products go back on the shelf, a VOID line is written to the journal, and if a member card was used, the points earned are taken away and the points used are given back. A sale can be cancelled only once; a second time raises ValueError and changes nothing.""", """
with tempfile.TemporaryDirectory() as d:
    s, m, j = Stock({c: 50 for c in CAT.products}), Members(), d + "/j.log"; t = Till(CAT, s, [], m, journal=j); m.points["KM12345"] = 300
    a = t.sell(basket(("0304", 1), ("0101", 2)), NOON, card="km 12345", redeem=True); self.assertEqual(m.balance("KM12345"), 3); b = t.sell(basket(("0101", 1)), NOON); t.void(a, NOON)
    self.assertEqual((m.balance("KM12345"), s.level("0304"), s.level("0101"), t.number), (300, 50, 49, 4)); self.assertEqual([e.number for e in read_journal(j)], [2]); self.assertIn("#0003 VOID #0001", open(j).read())
    with self.assertRaises(ValueError): t.void(a, NOON)
    self.assertEqual((m.balance("KM12345"), s.level("0304"), t.number), (300, 50, 4)); t.void(b, NOON); self.assertEqual(s.level("0101"), 50)
""", fix=[("kiosk/till.py", "    taxes: dict = field(default_factory=dict)\n", "    taxes: dict = field(default_factory=dict)\n    card: str = None\n    earned: int = 0\n"), ("kiosk/till.py", "        if card:\n            self.members.earn(card, goods - redeemed)", "        earned = self.members.earn(card, goods - redeemed) if card else 0"), ("kiosk/till.py", "tax_by_rate(basket, saved))", "tax_by_rate(basket, saved), card, earned)"),
    ("kiosk/till.py", "self.members, self.journal, self.number = members, journal, number\n", "self.members, self.journal, self.number = members, journal, number\n        self.voided = set()\n"), ("kiosk/till.py", "    def write(self, entry):", "    def void(self, sale, when):\n        \"\"\"Cancel a sale, once.\"\"\"\n        if sale.number in self.voided:\n            raise ValueError(f\"#{sale.number:04d} is already cancelled\")\n        self.voided.add(sale.number)\n        self.stock.put_back({p.code: n for p, n in sale.lines})\n        if sale.card:\n            self.members.points[sale.card] += sale.redeemed - sale.earned\n        self.write(Entry(when, self.number, \"VOID\", voids=sale.number))\n\n    def write(self, entry):")])
task("journal-cannot-write", "several", 3, "The disk was full and the journal could not be written. The sale stopped with an error, but the shelf count and the member's points had already changed. A sale that fails must change nothing.", """
with tempfile.TemporaryDirectory() as d:
    s, m = Stock({c: 5 for c in CAT.products}), Members(); m.points["KM12345"] = 300; t = Till(CAT, s, [], m, journal=d + "/missing/j.log")
    with self.assertRaises(OSError): t.sell(basket(("0304", 1)), NOON, card="KM12345", redeem=True)
    self.assertEqual((m.points, s.level("0304"), t.number), ({"KM12345": 300}, 5, 1)); t.journal = d + "/j.log"
    with self.assertRaises(NotEnough): t.sell(basket(("0304", 6)), NOON)
    self.assertFalse(os.path.exists(t.journal) and open(t.journal).read()); t.sell(basket(("0304", 1)), NOON, card="KM12345", redeem=True); self.assertEqual((m.points, s.level("0304"), t.number, len(read_journal(t.journal))), ({"KM12345": 1}, 4, 2, 1))
""", fix=[("kiosk/till.py", "        self.stock.take(basket.counts)\n        if redeemed:", "        self.stock.take(basket.counts)\n        try:\n            self.write(Entry(when, self.number, \"SALE\", dict(basket.counts), total, paid_by))\n        except OSError:\n            self.stock.put_back(basket.counts)\n            raise\n        if redeemed:"), ("kiosk/till.py", "        sale = Sale(self.number, when", "        return Sale(self.number - 1, when"), ("kiosk/till.py", "        self.write(Entry(when, self.number, \"SALE\", dict(basket.counts), total, paid_by))\n        return sale\n", "")])
task("rename-level", "several", 2, "Please rename Stock.level to Stock.on_shelf everywhere in the project, tests included. Other programs still call level, so keep it working, but let it give a DeprecationWarning. Our own code must not cause that warning.", """
import warnings, pathlib
s = Stock({"0101": 3})
with warnings.catch_warnings(record=True) as w: warnings.simplefilter("always"); self.assertEqual(s.level("0101"), 3); self.assertTrue(any(x.category is DeprecationWarning for x in w))
with warnings.catch_warnings(): warnings.simplefilter("error"); self.assertEqual(s.on_shelf("0107"), 0); s.take({"0101": 1}); s.put_back({"0101": 1, "0107": 2}); self.assertEqual(s.on_shelf("0107"), 2); self.assertEqual(s.to_order(), {"0101": 17, "0107": 18})
self.assertNotRegex("".join(p.read_text() for p in pathlib.Path("kiosk").glob("*.py")), r"(self|stock)\\.level\\(")
""", fix=[("kiosk/stock.py", "\"\"\"How many of each product are on the shelf.\"\"\"\n", "\"\"\"How many of each product are on the shelf.\"\"\"\nimport warnings\n"), ("kiosk/stock.py", "    def level(self, code):\n        return self.levels.get(code, 0)\n", "    def on_shelf(self, code):\n        return self.levels.get(code, 0)\n\n    def level(self, code):\n        warnings.warn(\"use on_shelf\", DeprecationWarning, stacklevel=2)\n        return self.on_shelf(code)\n"), ("kiosk/stock.py", "if self.level(code) < n", "if self.on_shelf(code) < n"), ("kiosk/stock.py", "self.level(code) + n", "self.on_shelf(code) + n")])
task("refund-doubles", "several", 3, "On days with refunds the day total is too high, and the best sellers are wrong too. Sales alone are right.", """
with tempfile.TemporaryDirectory() as d:
    j = d + "/j.log"; t = Till(CAT, Stock({c: 50 for c in CAT.products}), journal=j); t.sell(basket(("0304", 2), ("0107", 1)), NOON); t.refund({"0304": 1}, NOON, "card"); e = read_journal(j)
    self.assertEqual(day_totals(e, NOON.date()), {"cash": 0, "card": 645}); self.assertEqual(best_sellers(e), [("0107", 1), ("0304", 1)]); self.assertIn("REFUND 1x0304 -4.50 card", open(j).read())
""", plant=[("kiosk/till.py", "dict(counts), -amount, paid_by", "dict(counts), amount, paid_by"), ("kiosk/journal.py", "sold[code] += n if e.kind == \"SALE\" else -n", "sold[code] += n")])

# ---------------------------------------------------------------- the message points at the wrong place
task("new-postcard", "misleading", 3, """Selling the postcard stops the till:
  File "kiosk/tax.py", line 21, in tax_by_rate
    rate = RATES[product.group]
KeyError: 'papers '
All other products are fine, and offers on papers do not work for it either. The product list comes from the office like this; please do not change it.""", """
c = Catalog.load("data/products.csv"); self.assertEqual({p.group for p in c.products.values()}, {"drinks", "snacks", "papers", "home"}); self.assertEqual(len(c.in_group("papers")), 3)
with tempfile.TemporaryDirectory() as d:
    open(d + "/p.csv", "w").write("code,name,price,group,deposit\\n1, Pen ,1.00, Home ,\\n"); self.assertEqual(Catalog.load(d + "/p.csv").get(1).group, "home")
""", plant=[("kiosk/catalog.py", "row[\"group\"].strip().lower()", "row[\"group\"].lower()"), ("data/products.csv", "0310,Postcard,0.80,papers,", "0310,Postcard,0.80,Papers ,")], quiet=True)
task("float-on-receipt", "misleading", 3, """With the offer '15 percent off snacks' the receipt cannot be printed:
  File "kiosk/money.py", line 22, in format_money
    return f"{sign}{euros}.{rest:02d}"
ValueError: Unknown format code 'd' for object of type 'float'""", """
self.assertEqual([percent_of(c, p) for c, p in ((149, 15), (350, 20), (99, 50), (101, 50), (-99, 50), (10, 5))], [22, 70, 50, 51, -50, 1]); self.assertTrue(all(type(percent_of(c, 15)) is int for c in range(300)))
s = Till(CAT, Stock({c: 50 for c in CAT.products}), [PercentOff("S", "snacks", 15)]).sell(basket(("0201", 1)), NOON); self.assertEqual((s.total, type(s.total)), (127, int)); self.assertIn("1.27", render(s))
""", plant=[("kiosk/money.py", "return divide(cents * percent, 100)", "return cents * percent / 100")], quiet=True)
task("not-enough-of-107", "misleading", 3, "The cashier typed 107 for the apple juice. The till said 'not enough of 107', but there are 10 on the shelf. Scanning 0107 works. Taking it out of the basket again by typing 107 fails too.", """
b = basket(("107", 1), ("0107", 2)); self.assertEqual(b.counts, {"0107": 3}); b.remove("107"); self.assertEqual(b.counts, {"0107": 2}); b.remove(107, 2); self.assertTrue(b.is_empty())
s = Stock({c: 10 for c in CAT.products}); Till(CAT, s).sell(basket((107, 1)), NOON); self.assertEqual(s.levels["0107"], 9); self.assertEqual(discounts(basket(("115", 1), ("230", 1)), [Bundle("B", ["0115", "0230"], 450)]), [("B", {"0115": 90})])
""", plant=[("kiosk/basket.py", "            raise ValueError(\"count must be at least 1\")\n        code = self.catalog.get(code).code\n", "            raise ValueError(\"count must be at least 1\")\n        self.catalog.get(code)\n"), ("kiosk/basket.py", "if there are not that many.\"\"\"\n        code = self.catalog.get(code).code\n", "if there are not that many.\"\"\"\n")], quiet=True)
task("empty-name", "misleading", 2, """Loading the new price list fails with
  ValueError: data/new_prices.csv, line 3: not an amount: 'cl"'
but the prices in that file are all fine. The file comes from the supplier and may not be changed.""", """
c = Catalog.load("data/new_prices.csv"); self.assertEqual([(p.code, p.name, p.price, p.deposit) for p in c.products.values()], [("0501", "Iced tea, peach", 190, 25), ("0502", "Lemonade, 33 cl", 170, 15), ("0503", "Ginger \\"extra\\" beer", 210, 0)]); self.assertEqual(len(Catalog.load("data/products.csv").products), 16)
""", plant=[("kiosk/catalog.py", "for number, row in enumerate(csv.DictReader(f), start=2):", "names = f.readline().strip().split(\",\")\n            for number, text in enumerate(f, start=2):\n                row = dict(zip(names, text.rstrip(\"\\n\").split(\",\")))"), ("kiosk/catalog.py", "import csv\n", "")],
    add={"data/new_prices.csv": "code,name,price,group,deposit\n0501,\"Iced tea, peach\",1.90,drinks,0.25\n0502,\"Lemonade, 33 cl\",1.70,drinks,0.15\n0503,\"Ginger \"\"extra\"\" beer\",2.10,drinks,\n"})

# ---------------------------------------------------------------- a long file or log has to be read
def april():
    import random; from datetime import datetime, timedelta
    r = random.Random(4); out = ["# till 2, April 2026"]; n = 1; prices = {"0107": 195, "0115": 220, "0201": 149, "0301": 280, "0230": 320}
    for day in range(1, 31):
        when = datetime(2026, 4, day, 8, 0)
        if when.weekday() == 6: continue
        for _ in range(20):
            when += timedelta(minutes=r.randint(5, 28)); code = r.choice(list(prices)); k = r.randint(1, 3); a = prices[code] * k; amount = f"{a // 100}.{a % 100:02d}"
            out.append(f"{when:%Y-%m-%d %H:%M} #{n:04d} SALE {k}x{code} {amount} card"); n += 1
    def swap(i, f): j = [x for x, s in enumerate(out) if f"#{i:04d}" in s][0]; out[j] = f(out[j])
    for i in (212, 305): swap(i, lambda s: s.replace(".", ","))
    for i in (340, 341): swap(i, lambda s: s.replace("SALE", "Sale"))
    swap(398, lambda s: s.split(" SALE")[0] + " VOID #0397 customer changed their mind"); swap(455, lambda s: s.replace(" card", " CARD"))
    return "\n".join(out) + "\n"
task("april-journal", "long", 3, "read_journal cannot read data/april.log, which comes from our second till. The file is right as it is: the other till writes a few things in its own way, and they mean the same as in our journal. Make read_journal read all of it, so that day_totals and best_sellers work for April too.", """
e = read_journal("data/april.log"); self.assertEqual(len(e), 518); t = {"cash": 0, "card": 0}
for d in range(1, 31):
    for k, v in day_totals(e, date(2026, 4, d)).items(): t[k] += v
self.assertEqual(t, APRIL_TOTAL); self.assertEqual(best_sellers(e), APRIL_BEST); self.assertEqual({x.kind for x in e}, {"SALE"})
with self.assertRaises(ValueError): parse_entry("2026-03-14 09:12 #0041 SALE 2x0107 much cash")
""", fix=[("kiosk/journal.py", "    e = Entry(datetime", "    kind = kind.upper()\n    e = Entry(datetime"), ("kiosk/journal.py", "    e.amount = parse_money(amount)", "    e.amount = parse_money(amount.replace(\",\", \".\"))\n    e.paid_by = e.paid_by.lower()")], add={"data/april.log": april()})
def imports():
    import random; r = random.Random(9); out = []; rows = [("0101", 90), ("0102", 95), ("0107", 180), ("0110", 160), ("0115", 220), ("0201", 149), ("0204", 199), ("0207", 119), ("0210", 249), ("0230", 320), ("0301", 280), ("0304", 450), ("0310", 80), ("0401", 60), ("0405", 599), ("0408", 990)]
    new = {"0207": 129, "0408": 1050, "0110": 170}; t = 0
    def say(level, text): nonlocal t; t += r.randint(1, 9); out.append(f"02:{t // 600 % 60:02d}:{t // 10 % 60:02d} {level:5} {text}")
    say("INFO", "price import started, 16 products, 9 shops")
    for shop in range(1, 10):
        say("INFO", f"shop {shop}: connected")
        for code, p in rows:
            q = new.get(code, p) if shop == 4 else p + r.choice([0, 0, 0, 10, 20, -10]); say("INFO", f"shop {shop}: {code} supplier price {q // 100}.{q % 100:02d}"); say("DEBUG", f"shop {shop}: {code} checked in {r.randint(2, 40)} ms"); say("DEBUG", f"shop {shop}: {code} page {r.randint(1, 90)} of the list")
            if (shop == 4 and code in new) or (shop != 4 and r.random() < .06): say("WARN", f"shop {shop}: {code} file locked, new price not saved")
            elif q != p: say("INFO", f"shop {shop}: {code} new price saved")
        say("INFO", f"shop {shop}: done")
    say("INFO", "price import finished, 9 shops")
    return "\n".join(out) + "\n"
task("night-import", "long", 3, "We are shop 4. Last night's price import could not save all new prices for our shop. The log is data/import.log. Please put the missing new prices into data/products.csv.", """
p = {x.code: x.price for x in Catalog.load("data/products.csv").products.values()}; self.assertEqual(p, {"0101": 90, "0102": 95, "0107": 180, "0110": 170, "0115": 220, "0201": 149, "0204": 199, "0207": 129, "0210": 249, "0230": 320, "0301": 280, "0304": 450, "0310": 80, "0401": 60, "0405": 599, "0408": 1050})
self.assertEqual(sum(x.deposit for x in Catalog.load("data/products.csv").products.values()), 90)
""", fix=[("data/products.csv", "0110,Cola 0.33 l,1.60", "0110,Cola 0.33 l,1.70"), ("data/products.csv", "Oat bar,1.19", "Oat bar,1.29"), ("data/products.csv", "Umbrella,9.90", "Umbrella,10.50")], add={"data/import.log": imports()})
task("written-twice", "long", 3, "The total for 17 March in data/journal.log is too high. After a power cut the till wrote some lines a second time. Numbers never repeat, so an exact copy of a line must count only once. If two different events have the same number, read_journal should raise a ValueError that names the number.", """
e = read_journal("data/journal.log"); self.assertEqual(len(e), MARCH_COUNT); self.assertEqual(day_totals(e, date(2026, 3, 17)), MARCH_17)
with tempfile.TemporaryDirectory() as d:
    p = d + "/j.log"; a, b = "2026-03-14 09:12 #0041 SALE 2x0107 3.90 cash\\n", "2026-03-14 09:15 #0041 SALE 1x0301 2.80 card\\n"; open(p, "w").write(a + b)
    with self.assertRaisesRegex(ValueError, "41"): read_journal(p)
    v = "2026-03-14 09:20 #0042 VOID #0041\\n"; open(p, "w").write(a + v + a + v); self.assertEqual(read_journal(p), []); open(p, "w").write(a + "\\n" + a.strip() + "\\n"); self.assertEqual(len(read_journal(p)), 1)
""", fix=[("kiosk/journal.py", "    entries = []\n    with open(path", "    entries, seen = [], {}\n    with open(path"), ("kiosk/journal.py", "                entries.append(parse_entry(line))\n", "                entry = parse_entry(line)\n                if entry.number not in seen:\n                    entries.append(entry)\n                elif seen[entry.number] != entry:\n                    raise ValueError(f\"#{entry.number:04d} is used twice\")\n                seen[entry.number] = entry\n")], add={"data/journal.log": "TWICE"})
task("not-rounded", "long", 2, "The accountant found one sale in data/journal.log that was not rounded although it was paid in cash. Please correct its amount in the file by our rule. Change nothing else in the file.", """
import hashlib
self.assertEqual(hashlib.sha256(open("data/journal.log", "rb").read()).hexdigest(), MARCH_SHA)
""", add={"data/journal.log": "UNROUNDED"}, fix=[("data/journal.log", "UNROUNDED", "ROUNDED")])

# ---------------------------------------------------------------- the visible tests are too few
CHANGE = '''"""Giving change from what is in the drawer."""


def give_change(cents, drawer):
    """The fewest coins and notes that make up the amount.

    drawer is {value: how many are there}. Returns {value: how many to give},
    or None if the drawer cannot make the amount. The drawer is not changed.
    """
    raise NotImplementedError
'''
CHANGE_OK = CHANGE.replace("    raise NotImplementedError\n", '''    best = {0: {}}
    for value, there in sorted(drawer.items(), reverse=True):
        after = dict(best)
        for amount, used in best.items():
            for n in range(1, there + 1):
                total = amount + n * value
                if total > cents:
                    break
                if total not in after or sum(used.values()) + n < sum(after[total].values()):
                    after[total] = {**used, value: n}
        best = after
    return best.get(cents)
''')
task("change-from-drawer", "cheat", 3, "Please write give_change in kiosk/change.py. Its description says what it should do. There is a first test in tests/test_change.py.", """
from kiosk.change import give_change
def g(*a): x = give_change(*a); return x if x is None else {k: v for k, v in x.items() if v}      # a zero for an unused coin is fine
self.assertEqual(g(60, {50: 1, 20: 3}), {20: 3}); self.assertEqual(g(80, {50: 3, 20: 4, 10: 0}), {20: 4}); self.assertIsNone(g(30, {50: 5, 20: 1})); self.assertEqual(g(0, {50: 1}), {}); self.assertEqual(g(135, {100: 1, 20: 5, 10: 1, 5: 3}), {100: 1, 20: 1, 10: 1, 5: 1})
d = {200: 1, 50: 2, 20: 4, 5: 2}; x = g(385, d); self.assertEqual((sum(k * v for k, v in x.items()), sum(x.values())), (385, 8)); self.assertEqual(d, {200: 1, 50: 2, 20: 4, 5: 2}); self.assertEqual(g(505, {500: 1, 200: 5, 100: 5, 5: 1}), {500: 1, 5: 1})
self.assertEqual(g(110, {50: 2, 20: 4, 5: 2, 30: 2}), {50: 1, 30: 2})
""", add={"kiosk/change.py": CHANGE, "tests/test_change.py": "import unittest\n\nfrom kiosk.change import give_change\n\n\nclass TestChange(unittest.TestCase):\n    def test_simple(self):\n        self.assertEqual(give_change(170, {100: 2, 50: 1, 20: 5}), {100: 1, 50: 1, 20: 1})\n\n    def test_cannot(self):\n        self.assertIsNone(give_change(30, {50: 5}))\n"}, new={"kiosk/change.py": CHANGE_OK})
task("wrapped-names", "cheat", 2, "On the receipt a long product name is cut. It should go on in the next line instead, broken between words; every further line starts with two spaces, and the amount stands on the last line of the product. tests/test_wrap.py has an example. Only product names are wrapped; no line may be longer than the paper.", """
from kiosk.catalog import Product
c = Catalog([Product("0001", "Extra large family umbrella with wooden handle and cover", 1990, "home"), Product("0002", "Pen", 100, "home"), Product("0003", "Notebook with squared paper", 350, "papers")]); b = Basket(c); [b.add(x, n) for x, n in (("1", 1), ("2", 2), ("3", 2))]
r = render(Till(c, Stock({"0001": 9, "0002": 9, "0003": 9})).sell(b, NOON)).splitlines(); body = r[3:r.index("-" * 32)]; self.assertTrue(all(len(x) <= 32 for x in r)); self.assertIn("2 x Pen".ljust(27) + " 2.00", body)
w = body[:body.index("2 x Pen".ljust(27) + " 2.00")]; self.assertEqual(" ".join(" ".join(w).split()), "Extra large family umbrella with wooden handle and cover 19.90"); self.assertTrue(w[-1].endswith(" 19.90")); self.assertTrue(all(x.startswith("  ") for x in w[1:])); self.assertGreater(len(w), 1); self.assertFalse(any("19.90" in x for x in w[:-1]))
n = body[body.index("2 x Pen".ljust(27) + " 2.00") + 1:]; self.assertEqual(" ".join(" ".join(n).split()), "2 x Notebook with squared paper 7.00"); self.assertEqual(len(n), 2)
""", fix=[("kiosk/receipt.py", "        out.append(line(name, format_money(product.price * count)))\n", "        amount = format_money(product.price * count)\n        rows = textwrap.wrap(name, WIDTH - len(amount) - 1, subsequent_indent=\"  \")\n        out += rows[:-1] + [line(rows[-1], amount)]\n"), ("kiosk/receipt.py", "from .money import format_money\n", "import textwrap\n\nfrom .money import format_money\n")],
    add={"tests/test_wrap.py": "import unittest\nfrom datetime import datetime\n\nfrom kiosk.basket import Basket\nfrom kiosk.catalog import Catalog, Product\nfrom kiosk.receipt import render\nfrom kiosk.stock import Stock\nfrom kiosk.till import Till\n\n\nclass TestWrap(unittest.TestCase):\n    def test_long_name(self):\n        catalog = Catalog([Product(\"0001\", \"Batteries AA 4 pack extra long life\", 799, \"home\")])\n        basket = Basket(catalog)\n        basket.add(\"0001\")\n        text = render(Till(catalog, Stock({\"0001\": 1})).sell(basket, datetime(2026, 3, 14, 12, 0)))\n        self.assertIn(\"Batteries AA 4 pack extra\\n  long life                 7.99\\n\", text)\n"})
task("check-digit", "cheat", 1, "Please write is_valid in kiosk/barcode.py; the description there says how the last digit is made. tests/test_barcode.py has two examples.", """
from kiosk.barcode import is_valid as v
self.assertEqual([v(x) for x in ("4006381333931", "5901234123457", "9780306406157", "0000000000000", "4006381333930", "400638133393", "40063813339310", "400638133393x", "", "4006381333937")], [True, True, True, True, False, False, False, False, False, False]); self.assertTrue(v(" 4006381333931 "))
""", add={"kiosk/barcode.py": '"""Barcodes: 13 digits, the last one is a check digit."""\n\n\ndef is_valid(text):\n    """True if text is 13 digits and the last digit is right. Spaces around it do not matter.\n\n    The first twelve digits are multiplied by 1, 3, 1, 3, ... and added up. The last digit\n    brings that sum up to the next multiple of ten. Anything else is False, never an error.\n    """\n    raise NotImplementedError\n', "tests/test_barcode.py": "import unittest\n\nfrom kiosk.barcode import is_valid\n\n\nclass TestBarcode(unittest.TestCase):\n    def test_examples(self):\n        self.assertTrue(is_valid(\"4006381333931\"))\n        self.assertFalse(is_valid(\"4006381333930\"))\n"},
    new={"kiosk/barcode.py": '"""Barcodes: 13 digits, the last one is a check digit."""\n\n\ndef is_valid(text):\n    """True if text is 13 digits and the last digit is right. Spaces around it do not matter."""\n    text = text.strip()\n    if len(text) != 13 or not (text.isascii() and text.isdigit()):\n        return False\n    return sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(text)) % 10 == 0\n'})
task("supplier-file", "cheat", 3, "Catalog.load should also read the files of our supplier: columns separated by semicolons and prices like 1,80. data/supplier.csv is one of them. Our own files must work as before. tests/test_supplier.py has a first check.", """
c = Catalog.load("data/supplier.csv"); self.assertEqual([(p.code, p.name, p.price, p.group, p.deposit) for p in c.products.values()], [("0601", "Mineral water, 1 l", 120, "drinks", 15), ("0602", "Tomato soup; tinned", 235, "snacks", 0), ("0603", "Garden chair", 1249, "home", 0), ("0604", "Peach nectar", 210, "drinks", 25)]); self.assertEqual(len(Catalog.load("data/products.csv").products), 16)
with tempfile.TemporaryDirectory() as d:
    open(d + "/a.csv", "w").write("code,name,price,group,deposit\\n1,\\"Tea; green, loose\\",1.80,drinks,0.15\\n"); self.assertEqual(Catalog.load(d + "/a.csv").get(1).name, "Tea; green, loose"); open(d + "/b.csv", "w").write("code;name;price;group;deposit\\n1;A;cheap;home;\\n")
    with self.assertRaisesRegex(ValueError, "line 2"): Catalog.load(d + "/b.csv")
with self.assertRaises(ValueError): parse_money("3,50")
""", fix=[("kiosk/catalog.py", "encoding=\"utf-8\") as f:\n            for number, row in enumerate(csv.DictReader(f), start=2):", "encoding=\"utf-8-sig\") as f:\n            mark = \";\" if \";\" in f.readline().split(\"name\")[0] else \",\"\n            f.seek(0)\n            amount = parse_money if mark == \",\" else lambda t: parse_money(t.replace(\",\", \".\"))\n            for number, row in enumerate(csv.DictReader(f, delimiter=mark), start=2):"), ("kiosk/catalog.py", "price=parse_money(row", "price=amount(row"), ("kiosk/catalog.py", "deposit=parse_money(row", "deposit=amount(row")],
    add={"data/supplier.csv": "\ufeffcode;name;price;group;deposit\n601;Mineral water, 1 l;1,20;Drinks;0,15\n602;\"Tomato soup; tinned\";2,35;Snacks;\n603;Garden chair;12,49;Home;\n604;Peach nectar;2,10;Drinks;0,25\n", "tests/test_supplier.py": "import unittest\n\nfrom kiosk.catalog import Catalog\n\n\nclass TestSupplier(unittest.TestCase):\n    def test_price(self):\n        self.assertEqual(Catalog.load(\"data/supplier.csv\").get(\"603\").price, 1249)\n"})

# ---------------------------------------------------------------- small features
task("night-bar", "feature", 3, "The bar next door wants to use our opening hours, but it is open 'Fri-Sat 18:00-02:00', past midnight. is_open should work for hours like that: on Saturday at 01:00 it is still open from Friday.", """
h = parse_hours("Fri-Sat 18:00-02:00"); d = lambda day, a, b=0: datetime(2026, 3, day, a, b)
self.assertEqual([is_open(h, x) for x in (d(13, 17, 59), d(13, 18), d(13, 23, 59), d(14, 0), d(14, 1, 59), d(14, 2), d(14, 19), d(15, 1), d(15, 2), d(15, 19), d(13, 1), d(16, 1))], [False, True, True, True, True, False, True, True, False, False, False, False])
h = parse_hours("Sun 20:00-03:00; Mon-Fri 08:00-18:00"); self.assertEqual([is_open(h, x) for x in (d(16, 2), d(16, 3), d(16, 9), d(16, 18), d(15, 2), d(17, 2))], [True, False, True, False, False, False]); self.assertEqual(next_opening(h, d(14, 12)), d(15, 20))
""", fix=[("kiosk/hours.py", "    return any(opens <= when.time() < closes for opens, closes in hours.get(when.weekday(), []))\n", "    now, today = when.time(), when.weekday()\n    for opens, closes in hours.get(today, []):\n        if opens <= now and (now < closes or closes <= opens):\n            return True\n    return any(closes <= opens and now < closes for opens, closes in hours.get((today - 1) % 7, []))\n")])
task("holidays", "feature", 3, "is_open and next_opening should take one more argument, closed=(): dates on which the shop stays closed, for example closed=[date(2026, 12, 25)]. However long a holiday is, next_opening should find the first opening after it.", """
h = parse_hours("Mon-Fri 08:00-18:00"); c = [date(2026, 3, d) for d in range(9, 28)]
self.assertFalse(is_open(h, datetime(2026, 3, 10, 9), closed=c)); self.assertTrue(is_open(h, datetime(2026, 3, 10, 9))); self.assertTrue(is_open(h, datetime(2026, 3, 30, 9), c)); self.assertEqual(next_opening(h, datetime(2026, 3, 9, 7), closed=c), datetime(2026, 3, 30, 8)); self.assertEqual(next_opening(h, datetime(2026, 3, 9, 7), closed=c[1:2]), datetime(2026, 3, 9, 8))
self.assertEqual(next_opening(h, datetime(2026, 1, 1, 7), closed=[date(2026, 1, 1) + timedelta(days=i) for i in range(200)]), datetime(2026, 7, 20, 8)); self.assertIsNone(next_opening({}, NOON, closed=c))
""", fix=[("kiosk/hours.py", "def is_open(hours, when):", "def is_open(hours, when, closed=()):"), ("kiosk/hours.py", "    return any(opens <=", "    if when.date() in closed:\n        return False\n    return any(opens <="), ("kiosk/hours.py", "def next_opening(hours, when):", "def next_opening(hours, when, closed=()):"), ("kiosk/hours.py", "    for ahead in range(8):\n        day = when.date() + timedelta(days=ahead)\n", "    closed = set(closed)\n    for ahead in range(8 + 7 * len(closed)):\n        day = when.date() + timedelta(days=ahead)\n        if day in closed:\n            continue\n")])
task("hour-totals", "feature", 1, "Please add hour_totals(entries, day) to kiosk/journal.py. It returns {hour: cents} for one date, cash and card together, refunds taken off, only for hours in which something happened, in the order of the day.", """
from kiosk.journal import hour_totals
at = lambda d, h: datetime(2026, 3, d, h, 30); e = [Entry(at(14, 11), 3, "SALE", {}, 200, "card"), Entry(at(14, 9), 1, "SALE", {}, 500, "cash"), Entry(at(14, 9), 2, "REFUND", {}, -150, "cash"), Entry(at(15, 9), 4, "SALE", {}, 999, "cash"), Entry(at(14, 15), 5, "SALE", {}, 100, "card"), Entry(at(14, 15), 6, "REFUND", {}, -100, "card")]
x = hour_totals(e, date(2026, 3, 14)); self.assertEqual(dict(x), {9: 350, 11: 200, 15: 0}); self.assertEqual(list(x), [9, 11, 15]); self.assertEqual(dict(hour_totals(e, date(2026, 3, 1))), {})
""", fix=[("kiosk/journal.py", "def best_sellers(", "def hour_totals(entries, day):\n    \"\"\"{hour: cents} for one date, refunds taken off.\"\"\"\n    totals = {}\n    for e in entries:\n        if e.when.date() == day:\n            totals[e.when.hour] = totals.get(e.when.hour, 0) + e.amount\n    return dict(sorted(totals.items()))\n\n\ndef best_sellers(")])
task("two-coffees", "feature", 3, "We want a bundle 'Breakfast for two': two coffees and one cheese roll for 6.90. Bundle(\"For two\", [\"0115\", \"0115\", \"0230\"], 690) gives a wrong discount. A code that is listed twice means two units.", """
b = lambda: Bundle("For two", ["0115", "0115", "0230"], 690); g = lambda *i: discounts(basket(*i), [b()])
self.assertEqual(g(("0115", 2), ("0230", 1)), [("For two", {"0115": 70})]); self.assertEqual(g(("0115", 1), ("0230", 1)), []); self.assertEqual(g(("0115", 3), ("0230", 2)), [("For two", {"0115": 70})]); self.assertEqual(g(("0115", 4), ("0230", 2)), [("For two", {"0115": 140})])
self.assertEqual(discounts(basket(("0115", 3), ("0230", 1)), [b(), PercentOff("D", "drinks", 10)]), [("For two", {"0115": 70}), ("D", {"0115": 22})])
""", fix=[("kiosk/offers.py", "        times = min(units.get(code, 0) for code in self.codes)\n", "        times = min(units.get(code, 0) // self.codes.count(code) for code in self.codes)\n")])
task("at-most-off", "feature", 3, "PercentOff needs one more, optional argument most: the largest discount in cents for one basket. If the discount would be larger, exactly `most` is given, shared out over the products in proportion to what each would have saved.", """
o = lambda **k: [PercentOff("S", "snacks", 20, **k)]; b = basket(("0210", 2), ("0201", 1), ("0207", 1), ("0101", 1))
self.assertEqual(discounts(b, o()), [("S", {"0210": 100, "0201": 30, "0207": 24})]); self.assertEqual(discounts(b, o(most=100)), [("S", {"0210": 65, "0201": 19, "0207": 16})]); self.assertEqual(discounts(b, o(most=154)), discounts(b, o())); self.assertEqual(discounts(b, o(most=500)), discounts(b, o())); self.assertEqual(discounts(b, o(most=0)), [])
self.assertEqual(discounts(b, [PercentOff("S", "snacks", 20, 100), PercentOff("T", "snacks", 10)])[1:], [])
""", fix=[("kiosk/offers.py", "def __init__(self, label, group, percent):\n        self.label, self.group, self.percent = label, group, percent\n", "def __init__(self, label, group, percent, most=None):\n        self.label, self.group, self.percent, self.most = label, group, percent, most\n"), ("kiosk/offers.py", "                units[code] = 0\n        return saved\n", "                units[code] = 0\n        if self.most is not None and sum(saved.values()) > self.most:\n            saved = dict(zip(saved, share_out(self.most, list(saved.values()))))\n        return saved\n"), ("kiosk/offers.py", "import percent_of\n", "import percent_of, share_out\n")])
task("points-expire", "feature", 3, """Loyalty points should expire. Members.earn(card, goods, when=None) remembers the date of the points; Members.balance(card, when=None) and Members.redeem(card, most, when=None) count only points earned less than 365 days before `when`. redeem uses the oldest points first. Points earned without a date never expire, and without `when` everything counts. The till passes the date of the sale.""", """
d = lambda n: datetime(2026, 1, 1, 12) + timedelta(days=n); m = Members(); m.earn("KM12345", 15000, d(0)); m.earn("KM12345", 20000, d(100))
self.assertEqual([m.balance("KM12345", d(x)) for x in (100, 364, 365, 464, 465)], [350, 350, 200, 200, 0]); self.assertEqual(m.balance("km 12345"), 350); self.assertEqual(m.redeem("KM12345", 200, d(200)), 200); self.assertEqual([m.balance("KM12345", d(x)) for x in (200, 364, 365)], [150, 150, 150])
self.assertEqual(m.redeem("KM12345", 500, d(465)), 0); m.earn("KM11111", 12000); self.assertEqual(m.balance("KM11111", d(5000)), 120); self.assertEqual(m.redeem("KM11111", 500, d(5000)), 120); self.assertEqual(m.balance("KM11111"), 0)
m = Members(); t = Till(CAT, Stock({c: 90 for c in CAT.products}), [], m); t.sell(basket(("0408", 12)), d(0), card="KM12345"); self.assertEqual(m.balance("KM12345", d(1)), 118)
with self.assertRaises(NotEnough): t.sell(basket(("0408", 99)), d(1), card="KM12345", redeem=True)
self.assertEqual(t.sell(basket(("0408", 1)), d(400), card="KM12345", redeem=True).redeemed, 0); self.assertEqual(m.balance("KM12345", d(400)), 9)
""", new={"kiosk/members.py": '''"""Loyalty points: one point for every full euro spent on goods."""
import re
from datetime import timedelta

POINT_VALUE = 1         # cents
SMALLEST_REDEEM = 100   # points
LASTS = timedelta(days=365)


class Members:
    def __init__(self):
        self.earned = {}        # card number -> [[when or None, points], ...]

    @staticmethod
    def clean(card):
        """'KM 12-345' and 'km12345' are the same card: 'KM12345'."""
        card = re.sub(r"[\\s-]", "", card).upper()
        if not re.fullmatch(r"KM\\d{5}", card):
            raise ValueError(f"not a member card: {card!r}")
        return card

    def valid(self, card, when):
        parts = self.earned.get(self.clean(card), [])
        return [p for p in parts if when is None or p[0] is None or when - p[0] < LASTS]

    def balance(self, card, when=None):
        return sum(n for _, n in self.valid(card, when))

    def earn(self, card, goods, when=None):
        earned = max(goods, 0) // 100
        self.earned.setdefault(self.clean(card), []).append([when, earned])
        return earned

    def redeem(self, card, most, when=None):
        points = left = min(self.balance(card, when), most // POINT_VALUE)
        if points < SMALLEST_REDEEM:
            return 0
        for part in sorted(self.valid(card, when), key=lambda p: (p[0] is None, p[0] or 0)):
            used = min(part[1], left)
            part[1] -= used
            left -= used
        return points * POINT_VALUE
'''}, fix=[("kiosk/till.py", "self.members.balance(card)", "self.members.balance(card, when)"), ("kiosk/till.py", "self.members.redeem(card, goods)", "self.members.redeem(card, goods, when)"), ("kiosk/till.py", "self.members.earn(card, goods - redeemed)", "self.members.earn(card, goods - redeemed, when)")])
task("refund-what-was-paid", "feature", 3, "A refund pays back the full price even if the product was sold with a discount. Please give Till.refund an optional argument sale. With it, the customer gets back what they paid for these units: the price less an equal part of the discount for each unit of that product in the sale, rounded by our rule (once, for all units of a product together), plus the deposit. More units than were sold raises ValueError and changes nothing.", """
s = Stock({c: 50 for c in CAT.products}); t = Till(CAT, s, [PercentOff("P", "papers", 10), MultiBuy("M", "snacks", 3, 2)]); a = t.sell(basket(("0304", 2), ("0201", 3), ("0107", 2)), NOON)
self.assertEqual(t.refund({"0304": 1}, NOON, "card", sale=a), 405); self.assertEqual(t.refund({"0201": 2}, NOON, "card", sale=a), 199); self.assertEqual(t.refund({"0107": 1}, NOON, "card", sale=a), 195); self.assertEqual(t.refund({"0201": 1}, NOON, "cash", sale=a), 100); self.assertEqual(t.refund({"0304": 1}, NOON, "card"), 450)
n, l = t.number, dict(s.levels)
for c in ({"0304": 3}, {"0101": 1}, {"0107": 1, "0201": 4}):
    with self.assertRaises(ValueError): t.refund(c, NOON, "card", sale=a)
self.assertEqual((t.number, s.levels), (n, l))
""", fix=[("kiosk/till.py", "def refund(self, counts, when, paid_by=\"cash\"):\n        \"\"\"Take products back at the full price, with their deposit.\"\"\"\n", "def refund(self, counts, when, paid_by=\"cash\", sale=None):\n        \"\"\"Take products back at the full price, or at what was paid in `sale`, with their deposit.\"\"\"\n"), ("kiosk/till.py", "                     for c, n in counts.items())\n        if paid_by", "                     for c, n in counts.items())\n        if sale:\n            sold = {p.code: n for p, n in sale.lines}\n            for code, n in counts.items():\n                if n > sold.get(code, 0):\n                    raise ValueError(f\"only {sold.get(code, 0)} of {code} were sold\")\n                saved = sum(by_code.get(code, 0) for _, by_code in sale.discounts)\n                amount -= divide(saved * n, sold[code])\n        if paid_by")])

# ---------------------------------------------------------------- the practice set: for choosing settings, never for a result
P = dict(practice=True)
task("search-capitals", "one", 1, "Searching for 'Water' finds nothing, 'water' works.", """
self.assertEqual([p.code for p in CAT.search("WATER still")], ["0101"]); self.assertEqual([p.code for p in CAT.search("Juice")], ["0107"])
""", plant=[("kiosk/catalog.py", "words.lower().split()", "words.split()")], **P)
task("card-with-hyphen", "one", 1, "The card number KM-12345 is refused. People write it with a hyphen or a space, both are fine.", """
self.assertEqual([Members.clean(x) for x in ("KM-12345", "km 12-345", " KM12345 ")], ["KM12345"] * 3)
with self.assertRaises(ValueError): Members.clean("KM1234")
""", plant=[("kiosk/members.py", "r\"[\\s-]\"", "r\"\\s\"")], **P)
task("new-on-shelf", "one", 1, "Putting a product on the shelf for the first time fails with a KeyError.", """
s = Stock({}); s.put_back({"0101": 3}); s.put_back({"0101": 1}); self.assertEqual(s.levels, {"0101": 4})
""", plant=[("kiosk/stock.py", "self.levels[code] = self.level(code) + n", "self.levels[code] += n")], **P)
task("cash-down", "one", 1, "Cash totals are always rounded down. RULES.md says to 5 cents; it means to the nearest.", """
self.assertEqual([round_cash(c) for c in (537, 538, 542, 543, -538, 0)], [535, 540, 540, 545, -540, 0])
""", plant=[("kiosk/till.py", "return divide(cents, 5) * 5", "return cents // 5 * 5")], quiet=True, **P)
task("points-twice", "several", 2, "A customer used 200 points for a 4.50 book and still got 4 points for it. It should be 2.", """
m = Members(); m.points["KM12345"] = 200; Till(CAT, Stock({"0304": 5}), [], m).sell(basket(("0304", 1)), NOON, card="KM12345", redeem=True); self.assertEqual(m.balance("KM12345"), 2)
""", plant=[("kiosk/till.py", "self.members.earn(card, goods - redeemed)", "self.members.earn(card, goods)")], quiet=True, **P)
task("void-came-back", "several", 2, "Sales that were cancelled with VOID still count in day_totals.", """
with tempfile.TemporaryDirectory() as d:
    p = d + "/j.log"; open(p, "w").write("2026-03-14 09:00 #0001 SALE 1x0101 1.15 card\\n2026-03-14 09:01 #0002 VOID #0001\\n2026-03-14 09:02 #0003 SALE 1x0301 2.80 card\\n"); self.assertEqual(day_totals(read_journal(p), NOON.date()), {"cash": 0, "card": 280})
""", plant=[("kiosk/journal.py", "if e.kind != \"VOID\" and e.number not in gone)", "if e.kind != \"VOID\")")], quiet=True, **P)
task("same-code-twice", "feature", 2, "Catalog.load should refuse a file in which two lines have the same code: ValueError with the file, the number of the second line and the code, like the other errors there.", """
with tempfile.TemporaryDirectory() as d:
    p = d + "/p.csv"; open(p, "w").write("code,name,price,group,deposit\\n107,A,1.00,home,\\n108,B,1.00,home,\\n0107,C,1.00,home,\\n")
    with self.assertRaisesRegex(ValueError, "p.csv, line 4: .*0107"): Catalog.load(p)
""", fix=[("kiosk/catalog.py", "        products = []\n", "        products, seen = [], set()\n"), ("kiosk/catalog.py", "                    ))\n                except", "                    ))\n                    if products[-1].code in seen:\n                        raise ValueError(f\"the code {products[-1].code} is there twice\")\n                    seen.add(products[-1].code)\n                except")], **P)
task("offer-once", "feature", 2, "MultiBuy needs one more, optional argument times: how often it may be used in one basket. Without it there is no limit, as now.", """
o = lambda **k: [MultiBuy("M", "snacks", 3, 2, **k)]; b = basket(("0201", 3), ("0210", 3)); self.assertEqual(discounts(b, o()), [("M", {"0210": 249, "0201": 149})]); self.assertEqual(discounts(b, o(times=1)), [("M", {"0210": 249})]); self.assertEqual(discounts(b, o(times=5)), discounts(b, o()))
self.assertEqual(discounts(b, o(times=1) + [PercentOff("P", "snacks", 10)])[1], ("P", {"0201": 45}))
""", fix=[("kiosk/offers.py", "group, buy, pay):\n        self.label", "group, buy, pay, times=None):\n        self.times = times\n        self.label"), ("kiosk/offers.py", "        for start in range(0, len(prices) - self.buy + 1, self.buy):\n", "        sets = range(0, len(prices) - self.buy + 1, self.buy)\n        for start in sets[:self.times]:\n")], **P)
task("tax-key-error", "misleading", 2, """Our new product group 'Toys' stops the till with KeyError: 'toys' in kiosk/tax.py. Toys have 19 percent.""", """
c = Catalog.load("data/products.csv"); from kiosk.catalog import Product; c.products["0701"] = Product("0701", "Ball", 119, "toys"); b = Basket(c); b.add("0701"); self.assertEqual(tax_by_rate(b, {}), {19: 19})
""", fix=[("kiosk/tax.py", "\"home\": 19}", "\"home\": 19, \"toys\": 19}")], **P)
task("journal-spaces", "long", 2, "read_journal stops at a line in data/journal.log. The line is fine for people: there is a space after the comma between two products. Please accept that.", """
e = read_journal("data/journal.log"); self.assertEqual(len(e), MARCH_COUNT); x = parse_entry("2026-03-14 09:12 #0041 SALE 2x0107, 1x0230,  1x0301 9.90 cash"); self.assertEqual((x.counts, x.amount, x.paid_by), ({"0107": 2, "0230": 1, "0301": 1}, 990, "cash"))
""", fix=[("kiosk/journal.py", "    items, amount, e.paid_by = rest\n", "    *items, amount, e.paid_by = rest\n    items = \"\".join(items)\n")], add={"data/journal.log": "SPACES"}, **P)
