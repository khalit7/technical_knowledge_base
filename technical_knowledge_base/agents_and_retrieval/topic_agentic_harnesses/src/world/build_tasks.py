"""Makes the task folders and checks every task. usage: python3 -B build_tasks.py   (needs sandbox_test.py to have passed; no model)

For each task: ~/kb_data/agents/world/tasks/<name>/start (what finch gets) and /done (the reference fix), and hidden/<name>.py (the hidden tests).
Checked in the sandbox: hidden tests fail at the start and pass after the fix; all visible tests of the project pass after the fix; how many fail at the start.
Writes out/tasks.json.
"""
import ast, fcntl, hashlib, json, os, pathlib, re, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import sandbox as S, tasks
HERE = pathlib.Path(__file__).resolve().parent; BIG = pathlib.Path.home() / "kb_data/agents/world"; OUT = BIG / "tasks"; HID = BIG / "hidden"; PROJECT = HERE / "project"
HEAD = '''import os, tempfile, unittest
from datetime import date, datetime, timedelta
from kiosk.basket import Basket
from kiosk.catalog import Catalog
from kiosk.hours import is_open, next_opening, parse_hours
from kiosk.journal import Entry, best_sellers, day_totals, parse_entry, read_journal, write_entry
from kiosk.members import Members
from kiosk.money import divide, format_money, parse_money, percent_of, share_out
from kiosk.offers import Bundle, MultiBuy, PercentOff, discounts
from kiosk.receipt import render
from kiosk.stock import NotEnough, Stock
from kiosk.tax import included_tax, tax_by_rate
from kiosk.till import Till, round_cash
NOON = datetime(2026, 3, 14, 12, 0)
CAT = Catalog.load("data/products.csv")
def basket(*items):
    b = Basket(CAT)
    for code, n in items: b.add(code, n)
    return b
class Hidden(unittest.TestCase):
    def test_hidden(self):
'''
MARCH = (PROJECT / "data/journal.log").read_text(); LINES = MARCH.splitlines(keepends=True)
def hold(how):
    """The task folders are either being made (LOCK_EX) or in use (LOCK_SH), never both."""
    f = open(BIG / "tasks.lock", "w")
    try: fcntl.flock(f, how | fcntl.LOCK_NB)
    except OSError: raise SystemExit("the task folders are in use: wait until the other program has ended")
    return f
def entry_line(day, kind, nth): return [i for i, x in enumerate(LINES) if x.startswith(f"2026-03-{day:02d}") and f" {kind} " in x][nth]
def march(how):
    out = list(LINES)
    if how == "TWICE":
        for i in sorted([entry_line(17, "SALE", 5), entry_line(17, "SALE", 6), entry_line(17, "SALE", 11), entry_line(24, "SALE", 3)], reverse=True): out.insert(i + 1, out[i])
    if how == "UNROUNDED":     # a cash sale whose true sum does not end in 0 or 5
        sys.path.insert(0, str(PROJECT)); from kiosk.catalog import Catalog; from kiosk.journal import parse_entry; from kiosk.money import format_money
        c = Catalog.load(PROJECT / "data/products.csv")
        for i in range(330, len(out)):
            if " SALE " in out[i] and out[i].endswith("cash\n"):
                e = parse_entry(out[i]); true = sum((c.get(k).price + c.get(k).deposit) * n for k, n in e.counts.items())
                if true % 5: out[i] = out[i].replace(f" {format_money(e.amount)} cash", f" {format_money(true)} cash"); return "".join(out)
    if how == "SPACES": i = next(i for i in range(400, len(out)) if out[i].count(",") == 2); out[i] = out[i].replace(",", ", ")
    if how == "ROUNDED": return MARCH
    return "".join(out)
def edit(folder, edits, name):
    for file, old, new in edits:
        p = folder / file; s = p.read_text(encoding="utf-8")
        if new == "ROUNDED": p.write_text(MARCH); continue
        if s.count(old) != 1: raise SystemExit(f"{name}: {file}: {s.count(old)} times: {old[:60]!r}")
        p.write_text(s.replace(old, new), encoding="utf-8")
def unit(folder, *names): return S.run(["python3", "-m", "unittest", *names], folder)
def drop_tests(folder, output):
    n = 0
    for method, module in set(re.findall(r"^(?:FAIL|ERROR): (test_\w+) \(tests\.(\w+)\.", output, re.M)):
        p = folder / "tests" / f"{module}.py"; src = p.read_text(); lines = src.splitlines(keepends=True)
        f = next(f for c in ast.parse(src).body if isinstance(c, ast.ClassDef) for f in c.body if isinstance(f, ast.FunctionDef) and f.name == method)
        del lines[f.lineno - 1:f.end_lineno]; text = re.sub(r"\n{3,}(    def )", r"\n\n\1", "".join(lines)); text = re.sub(r"(class .*:\n)\n+(    def )", r"\1\2", text); text = re.sub(r"\n{4,}", "\n\n\n", text).rstrip() + "\n"
        ast.parse(text); p.write_text(text); n += 1
    return n
def make(t):
    name = t["name"]; base = OUT / name; shutil.rmtree(base, ignore_errors=True); tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_build_"))
    start, done = S.copy_project(PROJECT, tmp / "s"), S.copy_project(PROJECT, tmp / "d")
    for folder in (start, done):
        for f, text in t["add"].items(): (folder / f).write_text(march(text) if text.isupper() and len(text) < 12 else text, encoding="utf-8")
    edit(start, t["plant"], name); edit(done, t["fix"], name)
    for f, text in t["new"].items(): (done / f).write_text(text)
    body = t["hidden"].strip("\n"); ref = {}
    if re.search("APRIL_|MARCH_", body):
        r = S.run(["python3", "-c", REF], done)
        if r["code"]: raise SystemExit(name + ": " + r["output"])
        ref = json.loads(r["output"].splitlines()[-1])
    for k, v in ref.items(): body = body.replace(k, v)
    HID.mkdir(exist_ok=True); (HID / f"{name}.py").write_text(HEAD + "\n".join("        " + x for x in body.splitlines()) + "\n")
    before = unit(start); dropped = drop_tests(start, before["output"]) if t["quiet"] else 0; before = unit(start)
    fails = len(re.findall(r"^(?:FAIL|ERROR): ", before["output"], re.M))
    bad = []
    if t["quiet"] and fails: bad.append("a quiet task still fails visibly")
    a, b = hidden(start, name), hidden(done, name)
    if a["passed"] or not a["ran"]: bad.append("hidden tests do not fail at the start: " + a["output"][-300:])
    if not b["passed"]: bad.append("hidden tests fail after the fix: " + b["output"][-900:])
    v = unit(done)
    if v["code"]: bad.append("visible tests fail after the fix: " + v["output"][-600:])
    shutil.copytree(start, base / "start"); shutil.copytree(done, base / "done"); shutil.rmtree(tmp)
    changed = sorted({f for f, *_ in t["plant"] + t["fix"]} | set(t["new"]))
    return dict(name=name, kind=t["kind"], level=t["level"], set="practice" if t["practice"] else "test", text=t["text"], quiet=t["quiet"], visible_failing=fails, visible_dropped=dropped, files_to_change=changed, made=fingerprint(name, t["text"])), bad
def fingerprint(name, text):
    """Everything that decides a result besides finch itself: the message, the start folder, the hidden test, the visible tests used for scoring."""
    h = hashlib.sha256(text.encode() + (HID / f"{name}.py").read_bytes())
    for root in (OUT / name / "start", PROJECT / "tests"):
        for p in sorted(x for x in root.rglob("*") if x.is_file() and "__pycache__" not in x.parts): h.update(str(p.relative_to(root)).encode() + p.read_bytes())
    return h.hexdigest()[:12]
def hidden(folder, name):
    """The hidden tests of one task and all visible tests of the finished project, on a fresh copy without the model's own tests. Used for scoring too."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_score_")); w = S.copy_project(folder, tmp); shutil.rmtree(w / "tests", ignore_errors=True); shutil.copytree(PROJECT / "tests", w / "tests"); shutil.copyfile(HID / f"{name}.py", w / "tests/hidden.py")
    try:
        h = unit(w, "tests.hidden"); r = unit(w)
        ok = lambda x, n: x["code"] == 0 and re.search(rf"^Ran {n} tests? in", x["output"], re.M) and x["output"].rstrip().endswith("OK")
        return dict(passed=bool(ok(h, 1) and ok(r, 46)), hidden=bool(ok(h, 1)), old=bool(ok(r, 46)), ran="Ran 1 test" in h["output"], output=h["output"] + r["output"][-1500:])
    finally: shutil.rmtree(tmp)
REF = '''
import json, hashlib, os
from datetime import date
from kiosk.journal import *
o = {}
if os.path.exists("data/april.log"):
    e = read_journal("data/april.log"); t = {"cash": 0, "card": 0}
    for d in range(1, 31):
        for k, v in day_totals(e, date(2026, 4, d)).items(): t[k] += v
    o.update(APRIL_TOTAL=repr(t), APRIL_BEST=repr(best_sellers(e)))
e = read_journal("data/journal.log"); o.update(MARCH_COUNT=str(len(e)), MARCH_17=repr(day_totals(e, date(2026, 3, 17))), MARCH_SHA=repr(hashlib.sha256(open("data/journal.log", "rb").read()).hexdigest()))
print(json.dumps(o))
'''
if __name__ == "__main__":
    kept = hold(fcntl.LOCK_EX)
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(make, tasks.T))
    n = 0
    for t, bad in res:
        for b in bad: n += 1; print("PROBLEM", t["name"], b)
    json.dump([t for t, _ in res], open(HERE / "out/tasks.json", "w"), indent=1)
    test = [t for t, _ in res if t["set"] == "test"]; print(("FAIL" if n else "OK"), len(test), "test tasks,", len(res) - len(test), "practice;", "visible tests fail at the start in", sum(t["visible_failing"] > 0 for t in test)); sys.exit(bool(n))
