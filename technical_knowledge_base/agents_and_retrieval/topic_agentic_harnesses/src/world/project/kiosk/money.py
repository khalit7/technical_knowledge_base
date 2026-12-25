"""Amounts of money. An amount is always a whole number of cents."""


def parse_money(text):
    """'3.50' -> 350, '12' -> 1200, '-0.05' -> -5."""
    text = text.strip()
    sign = -1 if text.startswith("-") else 1
    euros, dot, cents = text.lstrip("-").partition(".")
    if not euros.isdigit() or (dot and not (cents.isdigit() and len(cents) == 2)):
        raise ValueError(f"not an amount: {text!r}")
    return sign * (int(euros) * 100 + int(cents or 0))


def format_money(cents):
    """350 -> '3.50', -5 -> '-0.05'."""
    sign = "-" if cents < 0 else ""
    euros, rest = divmod(abs(cents), 100)
    return f"{sign}{euros}.{rest:02d}"


def divide(amount, by):
    """Divide and round to a whole cent; half a cent goes away from zero."""
    sign = -1 if amount < 0 else 1
    return sign * ((2 * abs(amount) + by) // (2 * by))


def percent_of(cents, percent):
    """20 percent of 350 -> 70."""
    return divide(cents * percent, 100)


def share_out(cents, weights):
    """Split an amount in proportion to the weights, without losing a cent.

    share_out(100, [1, 1, 1]) -> [34, 33, 33]
    """
    total = sum(weights)
    if total == 0:
        return [0] * len(weights)
    shares = [cents * w // total for w in weights]
    left = cents - sum(shares)
    order = sorted(range(len(weights)), key=lambda i: -(cents * weights[i] % total))
    for i in order[:left]:
        shares[i] += 1
    return shares
