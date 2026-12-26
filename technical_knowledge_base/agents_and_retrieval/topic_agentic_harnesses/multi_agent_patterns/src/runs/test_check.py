"""Does the check of a finished feature accept right ways of writing it, and refuse wrong ones? Plain Python, no model and no code written by a model. usage: python3 -B test_check.py [another features.py]   (exit 1 if a case goes wrong)
Every text below is one that the model's code really made in a counted try, or such a text with one figure changed. On the checker of the first count (25 December 2026) ten of the cases go wrong."""
import importlib.util, pathlib, re, sys
from datetime import time
W = pathlib.Path(__file__).resolve().parents[3] / "src/world"; sys.path.insert(0, str(W / "project")); import os; os.chdir(W / "project")
p = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent / "features.py"
s = importlib.util.spec_from_file_location("f", p); f = importlib.util.module_from_spec(s); s.loader.exec_module(f); F = {x["name"]: x for x in f.F}
def judge(name, text=None, value=None):
    code = f.check_code(F[name]).split("out = {}")[0]; g = {}; exec(code, g)
    if text is not None: return all(any(g["in_text"](w, text) for w in fact) for fact in g["FACTS"])
    ls = g["leaves"](value); return all(any(g["in_value"](w, ls) for w in fact) for fact in g["FACTS"])
H = lambda a, b, c="": f"{a} 2 23.45*{c}\n{b} 1 56.78"; Dm = [(8, 12), (14, 18)]
week = lambda n: [(d, [(time(8), time(12)), (time(14, 30), time(18))]) for d in n[:5]] + [(n[5], [(time(9, 15), time(13))]), (n[6], [])]
LONG = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]; M = "Apple juice 0.33 l: 21 units, 37.80%s\nBatteries AA 4 pack: 7 units, 41.93%s\nDark chocolate: 3 units, 7.47%s\nTotal: 31 units"
P = lambda k: [{"card": "KM22222", "points": 1475, "worth": 1475 * k}, {"card": "KM33333", "points": 836, "worth": 836 * k}, {"card": "KM11111", "points": 120, "worth": 120 * k}]
hours = lambda s9, s13: {"hours": [{"hour": 9, "sales": s9, "money": 2345}, {"hour": 13, "sales": s13, "money": 5678}], "busiest": 9}
CASES = [("hour as 9", True, "busy-hours", H("9", "13"), None), ("hour as 09:00", True, "busy-hours", H("09:00", "13:00"), None), ("hour as 09, count in brackets", True, "busy-hours", "09 23.45 (2) *\n13 56.78 (1)", None),
 ("a star on both lines", False, "busy-hours", "09:00 2 23.45 *\n13:00 1 56.78 *", None), ("no number of sales", False, "busy-hours", "09 23.45*\n13 56.78", None), ("wrong number of sales", False, "busy-hours", "9 3 23.45*\n13 1 56.78", None), ("9.02 for 2 sales at 9", False, "busy-hours", "09.02 23.45 *\n13.01 56.78", None),
 ("value: right", True, "busy-hours", None, hours(2, 1)), ("value: hour as a time", True, "busy-hours", None, {time(9): (2, 2345), time(13): (1, 5678)}), ("value: units counted, not sales", False, "busy-hours", None, hours(2, 9)),
 ("money without cents sign", True, "month-list", M % ("", "", ""), None), ("37.80 cents", False, "month-list", M % (" cents", " cents", " cents"), None),
 ("points worth 14.75", True, "points-list", "KM22222 1475 14.75\nKM33333 836 8.36\nKM11111 120 1.20", None), ("points worth 1475.00", False, "points-list", "KM22222 1475 1475.00\nKM33333 836 836.00\nKM11111 120 120.00", None), ("value: worth right", True, "points-list", None, P(1)), ("value: worth in euros", True, "points-list", None, P(.01)), ("value: worth a hundred times too high", False, "points-list", None, P(100)),
 ("value: days in full", True, "door-sign", None, week(LONG)), ("value: days short", True, "door-sign", None, week([d[:3] for d in LONG])), ("times with seconds", False, "door-sign", "\n".join(f"{d}: 08:00:00-12:00:00; 14:30:00-18:00:00" for d in LONG[:5]) + "\nSaturday: 09:15:00-13:00:00\nSunday: closed", None), ("days in full", True, "door-sign", "\n".join(f"{d}: 08:00-12:00, 14:30-18:00" for d in LONG[:5]) + "\nSaturday: 09:15-13:00\nSunday: closed", None),
 ("day sheet", True, "day-sheet", "Sales: 8\nRefunds: 2\nCash: 39.50\nCard: 21.11\nBest: 0301", None), ("wrong refunds", False, "day-sheet", "Sales: 8\nRefunds: 4\nCash: 39.50\nCard: 21.11\nBest: 0301", None)]
bad = 0
for name, want, feat, text, value in CASES:
    got = judge(feat, text, value); bad += got != want; print("ok   " if got == want else "WRONG", "accepts" if got else "refuses", "|", name)
print("wrong", bad, "of", len(CASES)); sys.exit(bad > 0)
