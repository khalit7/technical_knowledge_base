"""How many of each product are on the shelf."""


class NotEnough(Exception):
    pass


class Stock:
    def __init__(self, levels):
        self.levels = dict(levels)      # code -> how many

    def level(self, code):
        return self.levels.get(code, 0)

    def take(self, counts):
        """Take everything in {code: count}, or nothing at all."""
        short = [code for code, n in counts.items() if self.level(code) < n]
        if short:
            raise NotEnough("not enough of " + ", ".join(sorted(short)))
        for code, n in counts.items():
            self.levels[code] -= n

    def put_back(self, counts):
        for code, n in counts.items():
            self.levels[code] = self.level(code) + n

    def to_order(self, smallest=5, target=20):
        """{code: how many to order} for products with fewer than `smallest` left."""
        return {code: target - n for code, n in sorted(self.levels.items()) if n < smallest}
