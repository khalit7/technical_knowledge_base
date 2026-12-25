"""Special offers. Each one takes the units it uses, so no unit is counted twice."""
from .money import percent_of


class PercentOff:
    """20 percent off everything in a group."""

    def __init__(self, label, group, percent):
        self.label, self.group, self.percent = label, group, percent

    def use(self, units, catalog):
        saved = {}
        for code in list(units):
            product = catalog.get(code)
            if product.group == self.group and units[code]:
                saved[code] = percent_of(product.price * units[code], self.percent)
                units[code] = 0
        return saved


class MultiBuy:
    """Buy 3, pay 2, within a group: in each set of 3 the cheapest is free."""

    def __init__(self, label, group, buy, pay):
        self.label, self.group, self.buy, self.pay = label, group, buy, pay

    def use(self, units, catalog):
        prices = []
        for code, n in units.items():
            product = catalog.get(code)
            if product.group == self.group:
                prices += [(product.price, code)] * n
        prices.sort(reverse=True)
        saved = {}
        for start in range(0, len(prices) - self.buy + 1, self.buy):
            taken = prices[start:start + self.buy]
            for price, code in taken:
                units[code] -= 1
            for price, code in taken[self.pay:]:
                saved[code] = saved.get(code, 0) + price
        return saved


class Bundle:
    """These products together for one price."""

    def __init__(self, label, codes, price):
        self.label, self.codes, self.price = label, codes, price

    def use(self, units, catalog):
        times = min(units.get(code, 0) for code in self.codes)
        full = sum(catalog.get(code).price for code in self.codes)
        if times == 0 or full <= self.price:
            return {}
        for code in self.codes:
            units[code] -= times
        return {self.codes[0]: (full - self.price) * times}


def discounts(basket, offers):
    """Try the offers in the order given. Returns [(label, {code: cents saved})]."""
    units = dict(basket.counts)
    found = []
    for offer in offers:
        saved = offer.use(units, basket.catalog)
        if sum(saved.values()) > 0:
            found.append((offer.label, saved))
    return found
