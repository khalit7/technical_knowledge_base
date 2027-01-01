"""Prices in cents."""
PRICES = {"bread": 320, "milk": 110, "cheese": 540}


def price_of(name):
    return PRICES[name]


def with_discount(cents, percent):
    """The price after a discount, rounded to whole cents."""
    return round(cents * (100 - percent) / 100)
