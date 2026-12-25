"""The till: turns a basket into a sale and writes it down."""
from dataclasses import dataclass, field
from datetime import datetime

from .journal import Entry, write_entry
from .money import divide
from .offers import discounts
from .tax import tax_by_rate


@dataclass
class Sale:
    number: int
    when: datetime
    lines: list
    discounts: list
    deposits: int
    redeemed: int
    rounding: int
    total: int
    paid_by: str
    given: int
    change: int
    taxes: dict = field(default_factory=dict)


def round_cash(cents):
    """Cash is paid in steps of 5 cents."""
    return divide(cents, 5) * 5


class Till:
    def __init__(self, catalog, stock, offers=(), members=None, journal=None, number=1):
        self.catalog, self.stock, self.offers = catalog, stock, offers
        self.members, self.journal, self.number = members, journal, number

    def sell(self, basket, when, paid_by="card", given=0, card=None, redeem=False):
        """Sell a basket. Nothing changes, on the shelf or on the card, if it fails."""
        if basket.is_empty():
            raise ValueError("the basket is empty")
        if paid_by not in ("cash", "card"):
            raise ValueError(f"cannot pay by {paid_by}")
        found = discounts(basket, self.offers)
        saved = {}
        for _, by_code in found:
            for code, cents in by_code.items():
                saved[code] = saved.get(code, 0) + cents
        goods = basket.goods() - sum(saved.values())
        if card:
            card = self.members.clean(card)
        usable = min(self.members.balance(card), goods) if card and redeem else 0
        redeemed = usable if usable >= 100 else 0
        total = goods - redeemed + basket.deposits()
        rounding = round_cash(total) - total if paid_by == "cash" else 0
        total += rounding
        if paid_by == "cash" and given < total:
            raise ValueError("not enough money given")
        self.stock.take(basket.counts)
        if redeemed:
            self.members.redeem(card, goods)
        if card:
            self.members.earn(card, goods - redeemed)
        sale = Sale(self.number, when, basket.lines(), found, basket.deposits(), redeemed,
                    rounding, total, paid_by, given if paid_by == "cash" else total,
                    given - total if paid_by == "cash" else 0, tax_by_rate(basket, saved))
        self.write(Entry(when, self.number, "SALE", dict(basket.counts), total, paid_by))
        return sale

    def refund(self, counts, when, paid_by="cash"):
        """Take products back at the full price, with their deposit."""
        amount = sum((self.catalog.get(c).price + self.catalog.get(c).deposit) * n
                     for c, n in counts.items())
        if paid_by == "cash":
            amount = round_cash(amount)
        self.stock.put_back(counts)
        self.write(Entry(when, self.number, "REFUND", dict(counts), -amount, paid_by))
        return amount

    def write(self, entry):
        if self.journal:
            with open(self.journal, "a", encoding="utf-8") as f:
                f.write(write_entry(entry) + "\n")
        self.number += 1
