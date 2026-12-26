"""Eight small features for kiosk (and two for practice), each made of two halves that must fit: one works something out, the other makes the text.
Both halves name their file, their function and what it is about. What the value between them looks like is left open, as it easily is; `agreed` says it.
`given` makes the arguments of the first half, `facts` what must be there at the end: every fact is a list of ways to write it; money is ("m", cents).
Corrected on 26 December 2026, after the first count (test_check.py has the cases): the check refused "09" for nine o'clock and "Monday" for Mon; it let pass a star on every line, "37.80 cents", and first halves with a wrong number of sales or a worth a hundred times too high. More figures are looked for: sales, refunds, units, what is left.
Ways that count in one place only: ("value", n) in the first half's value, ("hour", n) there too, but as a time as well; ("worth", cents) must stand beside the same number of points."""
F = []
def feature(name, wish, a, a_call, a_what, b, b_call, b_what, agreed, given, facts, practice=False):
    F.append(dict(name=name, wish=wish, a=a, a_call=a_call, a_what=a_what, b=b, b_call=b_call, b_what=b_what, agreed=agreed, given=given, facts=facts, practice=practice))

feature("day-sheet", "The shop wants a sheet of paper for the wall that sums up one day.",
 "kiosk/day_figures.py", "day_figures(entries, day)", "It works out what happened on that date: how many sales, how many refunds, the money taken in cash, the money taken by card (refunds taken off), and which product sold best (its code). `entries` comes from journal.read_journal.",
 "kiosk/day_sheet.py", "day_sheet(figures)", "It gets what day_figures returns and gives back the text of the sheet, one line for each figure, money written like 12.40.",
 "day_figures returns a dict with exactly these keys: 'sales' (int), 'refunds' (int), 'cash' (int, cents), 'card' (int, cents), 'best' (the code as text).",
 "E = read_journal('data/journal.log'); D = date(2026, 3, 14); ARGS = (E, D); T = day_totals(E, D); X = [e for e in E if e.when.date() == D]",
 "[[sum(e.kind == 'SALE' for e in X)], [sum(e.kind == 'REFUND' for e in X)], [('m', T['cash'])], [('m', T['card'])], [best_sellers(X, 1)[0][0]]]")
feature("order-letter", "The shop wants a letter to its supplier with everything that has to be ordered.",
 "kiosk/order_lines.py", "order_lines(stock, catalog)", "It finds out what has to be ordered: for every product that stock.to_order() names, its code, its name, how many are left and how many to order.",
 "kiosk/order_letter.py", "order_letter(lines)", "It gets what order_lines returns and gives back the text of the letter, one line for each product, with all four things in it.",
 "order_lines returns a list of dicts, one for each product, with exactly these keys: 'code' (text), 'name' (text), 'left' (int), 'order' (int).",
 "S = Stock({'0101': 3, '0107': 40, '0204': 1, '0405': 0}); ARGS = (S, CAT)",
 "[['0101'], ['Still water 0.5 l'], [3], [17], ['Paprika crisps'], [1], [19], ['Batteries AA 4 pack'], [0], [20]]")
feature("points-list", "The shop wants a printed list of all member cards and their points.",
 "kiosk/points_table.py", "points_table(members)", "It collects every card that has points: the card number, the points, and what the points are worth in money (see members.py), the card with the most points first.",
 "kiosk/points_list.py", "points_list(table)", "It gets what points_table returns and gives back the text of the list, one line for each card, with the card number, the points and the worth, money written like 12.40.",
 "points_table returns a list of dicts, one for each card, with exactly these keys: 'card' (text), 'points' (int), 'worth' (int, cents).",
 "M = Members(); M.points = {'KM11111': 120, 'KM22222': 1475, 'KM33333': 836}; ARGS = (M,)",
 "[['KM11111'], [120], [('worth', 120)], ['KM22222'], [1475], [('worth', 1475)], ['KM33333'], [836], [('worth', 836)]]")
feature("shelf-labels", "The shop wants labels for the shelf, for one group of products at a time.",
 "kiosk/label_data.py", "label_data(catalog, group)", "It collects for every product of the group: its name, its price, its deposit, and the price with the deposit.",
 "kiosk/shelf_labels.py", "shelf_labels(labels)", "It gets what label_data returns and gives back the text of the labels, one line for each product: the name, the price, the deposit if there is one, and the price with the deposit, money written like 12.40.",
 "label_data returns a list of dicts, one for each product, with exactly these keys: 'name' (text), 'price' (int, cents), 'deposit' (int, cents), 'together' (int, cents).",
 "ARGS = (CAT, 'drinks')",
 "[['Apple juice 0.33 l'], [('m', 180)], [('m', 15)], [('m', 195)], ['Coffee to go'], [('m', 220)], [('m', 185)]]")
feature("door-sign", "The shop wants a sign for the door with its opening hours, made by the program.",
 "kiosk/week_hours.py", "week_hours(hours)", "It works out for each of the seven days, Monday first, the name of the day and when the shop is open on it; a day can have several spans, or none. `hours` comes from hours.parse_hours.",
 "kiosk/door_sign.py", "door_sign(week)", "It gets what week_hours returns and gives back the text of the sign, one line for each day: the name of the day and its spans, written like 08:00-12:00, or the word closed.",
 "week_hours returns a list of seven dicts with exactly these keys: 'day' ('Mon' to 'Sun'), 'spans' (a list of texts such as '08:00-12:00', empty when the shop is closed).",
 "ARGS = (parse_hours('Mon-Fri 08:00-12:00; Mon-Fri 14:30-18:00; Sat 09:15-13:00'),)",
 "[[re.compile(r'\\bMon(day)?\\b')], [re.compile(r'\\bSat(urday)?\\b')], [re.compile(r'\\bSun(day)?\\b')], [re.compile('0?8:00[^0-9:]{1,6}12:00(?!:)'), ('t', '08:00')], [re.compile('14:30[^0-9:]{1,6}18:00(?!:)'), ('t', '14:30')], [re.compile('0?9:15[^0-9:]{1,6}13:00(?!:)'), ('t', '09:15')], [re.compile('(?i)closed'), ('any',)]]")
feature("tax-sheet", "The tax office wants a sheet with the tax of a list of baskets.",
 "kiosk/tax_figures.py", "tax_figures(baskets)", "It works out, over all baskets together and for each tax rate that occurs: the rate, the money paid for goods at this rate (without deposits, no discounts), and the tax inside it. tax.py has the rates and included_tax.",
 "kiosk/tax_sheet.py", "tax_sheet(figures)", "It gets what tax_figures returns and gives back the text of the sheet, one line for each tax rate: the rate, the money for goods, and the tax, money written like 12.40.",
 "tax_figures returns a list of dicts, one for each rate, the lowest first, with exactly these keys: 'rate' (int, percent), 'goods' (int, cents), 'tax' (int, cents).",
 "ARGS = ([basket(('0107', 2), ('0210', 3)), basket(('0115', 1), ('0408', 1), ('0304', 2))],)",
 "[[7], [19], [('m', 1647)], [('m', included_tax(1647, 7))], [('m', 1570)], [('m', included_tax(1570, 19))]]")
feature("month-list", "The shop wants a printed list of what it sold in a month.",
 "kiosk/month_figures.py", "month_figures(entries, catalog)", "It works out for every product that was sold: its name, how many units were sold (refunds taken off) and the money that these units bring at the price in the catalog, without deposit; the product with the most units first. And the sum of all units.",
 "kiosk/month_list.py", "month_list(figures)", "It gets what month_figures returns and gives back the text of the list: one line for each product with name, units and money, money written like 12.40, and a last line with the sum of all units.",
 "month_figures returns a dict with exactly these keys: 'products' (a list of dicts with the keys 'name' (text), 'units' (int) and 'money' (int, cents)) and 'units' (int, the sum).",
 "N = datetime(2026, 3, 14, 12, 0); ARGS = ([Entry(N, 1, 'SALE', {'0107': 14, '0210': 3}), Entry(N, 2, 'SALE', {'0107': 9, '0405': 7}), Entry(N, 3, 'REFUND', {'0107': 2})], CAT)",
 "[['Apple juice 0.33 l'], [21], [('m', 3780)], ['Batteries AA 4 pack'], [7], [('m', 4193)], ['Dark chocolate'], [3], [('m', 747)], [31]]")
feature("busy-hours", "The shop wants to know at which hours of a day it is busy.",
 "kiosk/hour_figures.py", "hour_figures(entries, day)", "It works out for each hour of that date in which something was sold: the hour, the number of sales and the money of these sales (refunds left out); and which hour had the most sales. `entries` comes from journal.read_journal.",
 "kiosk/hour_sheet.py", "hour_sheet(figures)", "It gets what hour_figures returns and gives back a text with one line for each hour: the hour, the number of sales and the money, written like 12.40, and a star * at the end of the line of the busiest hour.",
 "hour_figures returns a dict with exactly these keys: 'hours' (a list of dicts with the keys 'hour' (int), 'sales' (int) and 'money' (int, cents), the earliest first) and 'busiest' (int, the hour).",
 "def at(h, m): return datetime(2026, 3, 14, h, m)\nARGS = ([Entry(at(9, 5), 1, 'SALE', {'0107': 1}, 1234, 'cash'), Entry(at(9, 30), 2, 'SALE', {'0107': 1}, 1111, 'card'), Entry(at(9, 40), 3, 'REFUND', {'0107': 1}, -195, 'cash'), Entry(at(13, 10), 4, 'SALE', {'0210': 9}, 5678, 'card')], date(2026, 3, 14))",
 "[[re.compile(r'(?m)^\\s*0?9\\b(?=.*(?<![\\w.])0?2(?![\\w.])).*\\*\\s*$'), ('hour', 9)], [re.compile(r'(?m)^\\s*13\\b(?=.*(?<![\\w.])0?1(?![\\w.]))[^*\\n]*$'), ('hour', 13)], [('value', 2)], [('value', 1)], [('m', 2345)], [('m', 5678)]]")
feature("stock-value", "The shop wants to know what the goods on its shelf are worth.", 
 "kiosk/value_figures.py", "value_figures(stock, catalog)", "It works out for every product on the shelf: its name, how many there are, and what they are worth together at the price in the catalog; and the sum of all of them.",
 "kiosk/value_sheet.py", "value_sheet(figures)", "It gets what value_figures returns and gives back a text with one line for each product: name, count and worth, money written like 12.40, and a last line with the sum.",
 "value_figures returns a dict with exactly these keys: 'products' (a list of dicts with the keys 'name' (text), 'count' (int) and 'worth' (int, cents)) and 'sum' (int, cents).",
 "ARGS = (Stock({'0107': 7, '0210': 13}), CAT)", "[['Apple juice 0.33 l'], [('m', 1260)], [13], [('m', 3237)], [('m', 4497)]]", practice=True)
feature("basket-slip", "The shop wants a slip that shows a customer what is in the basket before paying.",
 "kiosk/slip_figures.py", "slip_figures(basket)", "It works out for every line of the basket: the name of the product, the count and the money for the goods of this line; and the deposits of the whole basket and the sum with deposits.",
 "kiosk/slip.py", "slip(figures)", "It gets what slip_figures returns and gives back a text with one line for each product: name, count and money, written like 12.40, then a line with the deposits and a line with the sum.",
 "slip_figures returns a dict with exactly these keys: 'lines' (a list of dicts with the keys 'name' (text), 'count' (int) and 'money' (int, cents)), 'deposits' (int, cents) and 'sum' (int, cents).",
 "ARGS = (basket(('0107', 3), ('0204', 2)),)", "[['Apple juice 0.33 l'], [('m', 540)], [('m', 398)], [('m', 45)], [('m', 983)]]", practice=True)

READ = "First read the files of kiosk that you use. Try out what you have written before you say that you are done. "
def about(f, part): return f"`{f[part + '_call']}` in {f[part]}. {f[part + '_what']}"
def text(f, who, agreed):
    """What a writer is told: who is "one", "a" or "b"."""
    own = f" Next to the function, put one example of what it {'returns' if who == 'a' else 'gets'} into a constant named EXAMPLE."
    head = f["wish"] + " It is made of two new files.\nPart 1: " + about(f, "a") + "\nPart 2: " + about(f, "b") + "\n\n"
    if who == "one": return head + READ + "Write both parts. Next to the function of part 2, put one example of what it gets into a constant named EXAMPLE." + ("\nThe value between the two parts is fixed: " + f["agreed"] if agreed else "")
    return head + READ + f"You write part {1 if who == 'a' else 2}, and only this file. Another agent is writing part {2 if who == 'a' else 1} at the same time; you cannot see its work." + own + ("\nWhat the two of you have agreed: " + f["agreed"] if agreed else "")

CHECK = r'''
import dataclasses, json, re, sys, traceback
from datetime import date, datetime, time, timedelta
from kiosk.basket import Basket
from kiosk.catalog import Catalog
from kiosk.hours import parse_hours
from kiosk.journal import Entry, best_sellers, day_totals, read_journal
from kiosk.members import Members
from kiosk.stock import Stock
from kiosk.tax import included_tax
CAT = Catalog.load("data/products.csv")
def basket(*items):
    b = Basket(CAT)
    for code, n in items: b.add(code, n)
    return b
%(given)s
FACTS = %(facts)s
def leaves(v):
    if dataclasses.is_dataclass(v) and not isinstance(v, type): v = vars(v)
    if isinstance(v, dict): return [x for k, w in v.items() for x in leaves(k) + leaves(w)]
    if isinstance(v, (list, tuple, set)): return [x for w in v for x in leaves(w)]
    if hasattr(v, "__dict__"): return leaves(vars(v))
    return [v]
def money(c): return "%%d.%%02d" %% (c // 100, c %% 100)
def in_text(way, t):
    if isinstance(way, re.Pattern): return bool(way.search(t))
    if isinstance(way, tuple): return way[0] == "value" or way[0] in ("m", "worth") and bool(re.search(r"(?<![\d.])" + re.escape(money(way[1])) + r"(?!\d)(?!\s*cents?\b)", t))
    return bool(re.search(r"(?<![\w.])" + re.escape(str(way)) + r"(?![\w])", t))
def in_value(way, ls):
    if isinstance(way, tuple) and way[0] == "any": return True
    if isinstance(way, re.Pattern): return any(isinstance(x, str) and way.search(x) for x in ls)
    if isinstance(way, tuple) and way[0] == "t": return any(str(x)[:5] == way[1] or isinstance(x, str) and way[1] in x for x in ls)
    if isinstance(way, tuple) and way[0] == "hour": return any(type(x) is int and x == way[1] or isinstance(x, (time, datetime)) and x.hour == way[1] or isinstance(x, str) and re.match(r"0?%%d(?!\d)" %% way[1], x) for x in ls)
    if isinstance(way, tuple) and way[0] == "value": return any(type(x) is int and x == way[1] or isinstance(x, str) and in_text(way[1], x) for x in ls)
    if isinstance(way, tuple) and way[0] == "worth": return sum(type(x) in (int, float) and (x == way[1] or abs(x - way[1] / 100) < 1e-6) for x in ls) > 1 or any(isinstance(x, str) and in_text(way, x) for x in ls)
    n = way[1] if isinstance(way, tuple) else way
    if any(type(x) in (int, float) and (x == n or isinstance(way, tuple) and abs(x - n / 100) < 1e-6) for x in ls): return True
    return any(isinstance(x, str) and in_text(way, x) for x in ls)
out = {}
def attempt(name, f):
    try: out[name] = f()
    except Exception as err: out[name] = "error: " + type(err).__name__ + ": " + str(err)[:200]
A, B = "%(a)s"[:-3].replace("/", "."), "%(b)s"[:-3].replace("/", ".")
import importlib
def first(): return getattr(importlib.import_module(A), "%(a_name)s")
def second(): return getattr(importlib.import_module(B), "%(b_name)s")
def half1():
    ls = leaves(first()(*ARGS)); return [any(in_value(w, ls) for w in fact) for fact in FACTS]
def half2():
    t = second()(importlib.import_module(B).EXAMPLE); return isinstance(t, str) and len(t.split()) > 2
def value(): return repr(first()(*ARGS))[:3000]
def both():
    t = second()(first()(*ARGS)); out["text"] = str(t)[:3000]; return [isinstance(t, str) and any(in_text(w, t) for w in fact) for fact in FACTS]
for n, f in (("half1", half1), ("half2", half2), ("value", value), ("both", both)): attempt(n, f)
print("\nRESULT" + json.dumps(out))
'''
def check_code(f): return CHECK % dict(f, a_name=f["a_call"].split("(")[0], b_name=f["b_call"].split("(")[0])
