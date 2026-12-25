"""What one customer is buying."""


class Basket:
    def __init__(self, catalog):
        self.catalog = catalog
        self.counts = {}            # code -> how many, in the order of scanning

    def add(self, code, count=1):
        if count < 1:
            raise ValueError("count must be at least 1")
        code = self.catalog.get(code).code
        self.counts[code] = self.counts.get(code, 0) + count

    def remove(self, code, count=1):
        """Take some out again. Nothing changes if there are not that many."""
        code = self.catalog.get(code).code
        have = self.counts.get(code, 0)
        if count < 1 or count > have:
            raise ValueError(f"cannot remove {count} of {code}, there are {have}")
        if count == have:
            del self.counts[code]
        else:
            self.counts[code] = have - count

    def lines(self):
        """(product, count) for every line, in the order of scanning."""
        return [(self.catalog.get(code), n) for code, n in self.counts.items()]

    def goods(self):
        """The price of everything, without deposits."""
        return sum(p.price * n for p, n in self.lines())

    def deposits(self):
        return sum(p.deposit * n for p, n in self.lines())

    def is_empty(self):
        return not self.counts
