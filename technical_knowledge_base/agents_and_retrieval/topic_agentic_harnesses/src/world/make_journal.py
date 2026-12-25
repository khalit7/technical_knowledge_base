"""Writes project/data/journal.log: March 2026, one shop, fixed seed. Prices come from the project's own catalogue, without offers."""
import os, random, sys
from datetime import datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "project"))
from kiosk.catalog import Catalog
from kiosk.journal import Entry, write_entry
from kiosk.till import round_cash
rnd = random.Random(26); cat = Catalog.load(os.path.join(HERE, "project/data/products.csv")); codes = list(cat.products)
weights = [9, 5, 8, 7, 14, 6, 6, 5, 4, 12, 13, 2, 3, 2, 1, 1]; out = ["# till 1, March 2026"]; number, sales = 1, []
for day in range(1, 32):
    date = datetime(2026, 3, day)
    if date.weekday() == 6: continue
    opens, minutes = (9, 240) if date.weekday() == 5 else (8, 600)
    out.append(f"# {date:%A}")
    for m in sorted(rnd.sample(range(minutes), 14 if minutes == 240 else 24)):
        when = date + timedelta(hours=opens, minutes=m); roll = rnd.random(); pay = "card" if rnd.random() < .45 else "cash"
        if roll < .03 and sales:
            old = sales.pop(); e = Entry(when, number, "VOID", voids=old)
        else:
            counts = {}
            for c in rnd.choices(codes, weights, k=rnd.choice([1, 1, 2, 2, 3])): counts[c] = counts.get(c, 0) + rnd.choice([1, 1, 1, 2])
            kind = "SALE"
            if roll > .96: kind, counts = "REFUND", {rnd.choice(codes): 1}
            amount = sum((cat.get(c).price + cat.get(c).deposit) * n for c, n in counts.items())
            if pay == "cash": amount = round_cash(amount)
            e = Entry(when, number, kind, counts, -amount if kind == "REFUND" else amount, pay)
            sales = sales[-3:] + [number] if kind == "SALE" else sales
        out.append(write_entry(e)); number += 1
open(os.path.join(HERE, "project/data/journal.log"), "w").write("\n".join(out) + "\n"); print(len(out), "lines,", number - 1, "events")
