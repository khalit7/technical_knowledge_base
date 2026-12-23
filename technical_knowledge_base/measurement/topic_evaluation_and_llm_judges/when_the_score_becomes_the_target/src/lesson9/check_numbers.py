"""check_numbers.py: every decimal number in the Reading and Advanced parts should match a value in out/lesson9.json
(rounded to the printed places) or be on the short list below of numbers traced elsewhere (sources, other lessons'
outputs, arithmetic shown on the page). Prints the numbers it cannot place.  usage: python3 check_numbers.py
"""
import glob, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
# traced elsewhere: lesson 0 and the training course (0.994, 30.7, 7.8, 0.956, 0.985, 0.619, 0.086, 12.8, 23.1, 3.50,
# 26.6, 58.0), the reward model's training (0.6834 -> 68.3), lesson 8 (36.7), lesson 7 (0.618), sources (Singhal 0.72 ...),
# by-hand arithmetic (log 4 = 1.386, 3/4 = 0.750, log 64 = 4.159, 63/64 = 0.984, a/q 1.875, 0.125, log terms 0.629 and
# 2.079, 0.9375, 0.693, 0.5), the fitted peak's derived values, request 157's scores (make_data hand).
KNOWN = set("""0.994 30.7 7.8 0.956 0.985 0.619 0.086 12.8 23.1 3.50 26.6 58.0 68.3 36.7 0.618 1.386 0.750 4.159 0.984 1.875
0.125 0.629 2.079 0.9375 0.693 0.5 0.26 0.28 0.59 0.62 0.8 1.2 0.3 0.4 0.6 0.7 0.1 0.2 0.18 0.15 1.78 3.2 1.61 0.114
0.12 0.34 0.17 0.10 0.07 2.53 1.12 0.08 0.14 0.597 2.96 2.39 2.38 2.03 0.89 0.58 0.35 0.84 0.31 0.95 1.84 0.19 1.0""".split())


def flat(x, out):
    if isinstance(x, dict):
        for v in x.values():
            flat(v, out)
    elif isinstance(x, list):
        for v in x:
            flat(v, out)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        out.append(float(x))
    return out


vals = flat(json.load(open(os.path.join(HERE, "out", "lesson9.json"))), [])
miss = {}
for f in sorted(glob.glob(os.path.join(HERE, "..", "parts", "[23]0_*.html"))):
    s = re.sub(r"<[^>]+>", " ", open(f).read())
    for m in re.finditer(r"(?<![\w.])(\d+\.\d+)(?![\w.])", s):
        t = m.group(1)
        if t in KNOWN:
            continue
        d = len(t.split(".")[1]); v = float(t)
        cands = [v, v / 100]
        if not any(abs(round(x, d) - c) < 1e-9 or abs(round(-x, d) - c) < 1e-9 or abs(round(x * 100, d) - c) < 1e-9
                   for x in vals for c in (v,)):
            miss.setdefault(t, []).append(os.path.basename(f))
for t, fs in sorted(miss.items(), key=lambda z: float(z[0])):
    print(t, sorted(set(fs)))
print("unplaced", len(miss))
