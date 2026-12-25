"""Sales tax. Prices include it; the receipt shows how much it was."""
from .money import divide

RATES = {"snacks": 7, "papers": 7, "drinks": 19, "home": 19}    # percent


def included_tax(cents, percent):
    """The tax inside a price that includes it: 119 at 19 percent -> 19."""
    return divide(cents * percent, 100 + percent)


def tax_by_rate(basket, saved):
    """{percent: tax} for a basket, after discounts. Deposits carry no tax.

    saved is {code: cents saved} for the whole basket.
    """
    paid = {}
    for product, count in basket.lines():
        rate = RATES[product.group]
        price = product.price * count - saved.get(product.code, 0)
        paid[rate] = paid.get(rate, 0) + price
    return {rate: included_tax(paid[rate], rate) for rate in sorted(paid)}
