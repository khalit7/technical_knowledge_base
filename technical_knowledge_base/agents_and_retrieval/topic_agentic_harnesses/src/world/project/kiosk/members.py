"""Loyalty points: one point for every full euro spent on goods."""
import re

POINT_VALUE = 1         # cents
SMALLEST_REDEEM = 100   # points


class Members:
    def __init__(self):
        self.points = {}        # card number -> points

    @staticmethod
    def clean(card):
        """'KM 12-345' and 'km12345' are the same card: 'KM12345'."""
        card = re.sub(r"[\s-]", "", card).upper()
        if not re.fullmatch(r"KM\d{5}", card):
            raise ValueError(f"not a member card: {card!r}")
        return card

    def balance(self, card):
        return self.points.get(self.clean(card), 0)

    def earn(self, card, goods):
        """goods is what was paid for goods, after discounts, without deposits."""
        card = self.clean(card)
        earned = max(goods, 0) // 100
        self.points[card] = self.points.get(card, 0) + earned
        return earned

    def redeem(self, card, most):
        """Use as many points as possible, but never for more than `most` cents."""
        card = self.clean(card)
        have = self.points.get(card, 0)
        points = min(have, most // POINT_VALUE)
        if points < SMALLEST_REDEEM:
            return 0
        self.points[card] = have - points
        return points * POINT_VALUE
