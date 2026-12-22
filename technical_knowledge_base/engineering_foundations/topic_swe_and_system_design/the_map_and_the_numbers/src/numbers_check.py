"""Every number the Reading and Advanced tab quote from a lesson must stand on that lesson's built page and on this page.
Run after ./build.sh: python3 numbers_check.py. Prints each miss; exit 1 if any. Lessons 12 to 14 were in review on
2026-12-22 (marked in review): rerun when they are final."""
import html, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; COURSE = HERE.parent.parent
SLUG = {}
def text(p):
    s = p.read_text(encoding="utf-8")
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).replace("\u00a0", " ")
ids = dict(re.findall(r"^\s*(\d+):\s*(\S+)$", (HERE / "lessons.txt").read_text(), flags=re.M))
def norm(s): return s.replace(" ", "").replace("\u2009", "")
Q = {  # lesson: strings that must be on both pages ("a|b": a on the lesson, b on this page)
 0: ["99.6%", "78 ms", "3,769", "2.5 s", "0.44 ms"],
 1: ["10.0", "39.2 s", "103.5"],
 2: ["600,000", "13.9 ms", "0.006", "18 MB", "78 MB", "0.38 s|0.38 s", "0.33", "65 ", "3,851"],
 3: ["100%", "7 of 23|7 of 23"], 4: ["ten"],
 5: ["22.0 ms", "48.7", "131.6", "22.8", "227.7", "2,520"],
 6: ["889", "222", "$42.10", "99.0%", "0.281 ms", "8 copies", "6.1", "0.4", "8.1", "6.0 ms", "51.9 ms", "1,469 ms", "1.92", "1.24", "$0.0504", "21 copies", "300 ", "$0.000101", "14.37 ms", "11.5"],
 7: ["39.9 s", "35.3 s", "1.18 ms", "48", "51", "57"],
 8: ["48", "46.0 s", "47 ms", "60", "1,060", "154"],
 9: ["500 of 500", "29.9 s", "3.6 ms", "3.0", "20 ms", "10 credits"],
 10: ["0.8 to 1.4 s", "19.4%", "79.6%", "10,000 users", "lease|lease of up to 30 s"],
 11: ["45%", "1.8%", "9.9%", "30%", "1,024", "27", "10 to 30 s"],
 12: ["119 ms", "3.6 s", "0.08 ms", "11 GB", "180 ms", "92 of 100", "250 ms"],
 13: ["$278", "$399", "$588", "$398", "$0.00358"],
 14: ["391", "723", "7,500", "6,900", "3%", "0.34 ms", "0.03", "8 million", "530", "1,667"]}
me = text(HERE.parent / "index.html"); bad = n = 0
for k, L in Q.items():
    t = text(COURSE / ids[str(k)] / "index.html")
    for q in L:
        a, b = (q.split("|") + [q])[:2]; n += 1
        for who, body, x in (("lesson", t, a), ("this page", me, b)):
            if norm(x) not in norm(body): print(f"MISS lesson {k}: {x!r} not on {who}"); bad += 1
import json
W = json.loads((HERE / "worked.json").read_text())   # the worked problem: its results as the page prints them
for k in ("tabs_avg", "tabs", "ask", "got_scan", "got_idx", "core_base", "core_badge", "copies_with", "push", "ten_copies", "ten_copies_plain", "ten_conn_plain", "ten_copies_60", "pool_full"):
    if k not in W: print("no key", k, "in worked.json", list(W)); bad += 1; continue
    n += 1; x = f"{W[k]:,}"
    if norm(x) not in norm(me): print("MISS worked", k, x); bad += 1
print(f"{n} numbers, {bad} misses; in review when written: lessons 12, 13, 14"); sys.exit(bool(bad))
