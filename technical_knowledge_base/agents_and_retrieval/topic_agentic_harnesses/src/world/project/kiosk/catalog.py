"""The products the shop sells, read from data/products.csv."""
import csv
from dataclasses import dataclass

from .money import parse_money


@dataclass(frozen=True)
class Product:
    code: str           # four digits, kept as text: '0107'
    name: str
    price: int          # cents, tax included
    group: str          # drinks, snacks, papers, home
    deposit: int = 0    # cents, for bottles that come back


class Catalog:
    def __init__(self, products):
        self.products = {p.code: p for p in products}

    @classmethod
    def load(cls, path):
        """Read a CSV file with the columns code, name, price, group, deposit."""
        products = []
        with open(path, newline="", encoding="utf-8") as f:
            for number, row in enumerate(csv.DictReader(f), start=2):
                try:
                    products.append(Product(
                        code=row["code"].strip().zfill(4),
                        name=row["name"].strip(),
                        price=parse_money(row["price"]),
                        group=row["group"].strip().lower(),
                        deposit=parse_money(row["deposit"] or "0"),
                    ))
                except ValueError as err:
                    raise ValueError(f"{path}, line {number}: {err}") from None
        return cls(products)

    def get(self, code):
        """The product with this code. '107' finds '0107'."""
        try:
            return self.products[str(code).zfill(4)]
        except KeyError:
            raise KeyError(f"no product {code}") from None

    def search(self, words):
        """Products whose name holds every word, in any order and any case."""
        wanted = words.lower().split()
        found = [p for p in self.products.values()
                 if all(w in p.name.lower() for w in wanted)]
        return sorted(found, key=lambda p: p.name)

    def in_group(self, group):
        return [p for p in self.products.values() if p.group == group.lower()]
