"""The journal: a text file with one line for everything the till did.

    2026-03-14 09:12 #0041 SALE 2x0107,1x0230 7.40 cash
    2026-03-14 09:20 #0042 REFUND 1x0107 -1.80 cash
    2026-03-14 09:31 #0043 VOID #0041

VOID cancels an earlier sale: it counts as if it had never happened.
"""
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime

from .money import format_money, parse_money


@dataclass
class Entry:
    when: datetime
    number: int
    kind: str                   # SALE, REFUND or VOID
    counts: dict = field(default_factory=dict)
    amount: int = 0             # cents, below zero for a refund
    paid_by: str = ""           # cash or card
    voids: int = 0              # the number of the sale a VOID cancels


def write_entry(e):
    head = f"{e.when:%Y-%m-%d %H:%M} #{e.number:04d} {e.kind}"
    if e.kind == "VOID":
        return f"{head} #{e.voids:04d}"
    items = ",".join(f"{n}x{code}" for code, n in e.counts.items())
    return f"{head} {items} {format_money(e.amount)} {e.paid_by}"


def parse_entry(line):
    day, clock, number, kind, *rest = line.split()
    e = Entry(datetime.fromisoformat(f"{day} {clock}"), int(number.lstrip("#")), kind)
    if kind == "VOID":
        e.voids = int(rest[0].lstrip("#"))
        return e
    items, amount, e.paid_by = rest
    for item in items.split(","):
        n, _, code = item.partition("x")
        e.counts[code] = e.counts.get(code, 0) + int(n)
    e.amount = parse_money(amount)
    return e


def read_journal(path):
    """Every entry that still counts, oldest first. Blank lines and # notes are skipped."""
    entries = []
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, start=1):
            if not line.strip() or line.startswith("#"):
                continue
            try:
                entries.append(parse_entry(line))
            except ValueError as err:
                raise ValueError(f"{path}, line {number}: {err}") from None
    gone = {e.voids for e in entries if e.kind == "VOID"}
    return sorted((e for e in entries if e.kind != "VOID" and e.number not in gone),
                  key=lambda e: (e.when, e.number))


def day_totals(entries, day):
    """{'cash': cents, 'card': cents} for one date, refunds taken off."""
    totals = {"cash": 0, "card": 0}
    for e in entries:
        if e.when.date() == day:
            totals[e.paid_by] += e.amount
    return totals


def best_sellers(entries, top=3):
    """[(code, units sold)], most first; equal counts in the order of the code."""
    sold = Counter()
    for e in entries:
        for code, n in e.counts.items():
            sold[code] += n if e.kind == "SALE" else -n
    ranked = sorted(sold.items(), key=lambda x: (-x[1], x[0]))
    return [(code, n) for code, n in ranked if n > 0][:top]
