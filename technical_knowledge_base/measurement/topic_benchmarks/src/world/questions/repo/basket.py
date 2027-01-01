"""A basket: names of goods and how many."""
from prices import price_of, with_discount


def total(basket, discount=0):
    """What the basket costs in cents. The discount (percent) counts for the whole basket."""
    cents = 0
    for name, count in basket.items():
        cents += price_of(name) * count
        cents = with_discount(cents, discount)
    return cents
