"""Plan first, two roles: the supplier's file can change a price,
but not what happens next."""
import re


def new_prices(read, ask_reader, ask_person, write):
    text = read("supplier.csv")                      # from outside
    rows = ask_reader("Give code;price, one per line.", text)
    good = [r for r in rows if re.fullmatch(r"\d{3,4};\d+,\d\d", r)]
    if ask_person(good, dropped=len(rows) - len(good)):
        write("new_prices.csv", good)
