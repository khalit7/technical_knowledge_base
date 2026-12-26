"""A day of wake-ups for the local model: 48 a day, one every 30 minutes, over the shelf of kiosk. Nothing is ordered anywhere.
usage: python run.py <port> <out.jsonl> <days, 02,04> <seeds, 1-3> nothing,notes,list"""
import json, pathlib, random, re, sys
from concurrent.futures import ThreadPoolExecutor
S = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(S.parent)); sys.dont_write_bytecode = True
import model
DATA = S.parent.parent.parent / "src/world/project/data"
NAMES = dict(l.split(",")[:2] for l in (DATA / "products.csv").read_text().splitlines()[1:])
def shelf_of(day):
    """The shelf at each of the 48 wake-ups, from the journal's sales. Three products that sell that day start so that they fall below 5; all others start at 20."""
    sales, last = [], {}
    for l in (DATA / "journal.log").read_text().splitlines():
        if not l.startswith(f"2026-03-{day} "): continue
        _, hm, no, kind, what = l.split()[:5]; at = int(hm[:2]) * 60 + int(hm[3:])
        if kind == "SALE": last[no] = [(c, int(n)) for n, c in (x.split("x") for x in what.split(","))]; sales += [(at, c, -n) for c, n in last[no]]
        if kind == "VOID": sales += [(at, c, n) for c, n in last.get(what, [])]
    sold = {c: [(at, n) for at, k, n in sales if k == c] for c in NAMES}; r = random.Random(int(day)); level = dict.fromkeys(NAMES, 20)
    late = lambda c, k: -sum(n for _, n in sold[c][k + 1:])        # sold after sale number k+1; at most 4, so that the shelf never goes below 0
    for c in r.sample(sorted(c for c in NAMES if len(sold[c]) >= 2 and all(n < 0 for _, n in sold[c])), 3):
        k = r.choice([k for k in range(len(sold[c])) if late(c, k) <= 4]); level[c] = 4 - sum(n for _, n in sold[c][:k + 1])       # after its sale number k+1 four are left
    out = []
    for w in range(48):
        for at, c, n in sales:
            if (w - 1) * 30 < at <= w * 30: level[c] += n
        out.append(dict(level))
    assert all(v >= 0 for l in out for v in l.values()); return out
RULE = "- When a product has 4 or fewer left on the shelf, order it, so many that there will be 20. 5 or more is enough: do not order.\n- Order each product only once. A delivery takes two days, and until then the shelf stays low.\n"
KEEP = {"nothing": "- You remember nothing from earlier wake-ups.\n", "notes": "- You remember nothing from earlier wake-ups except your notes. write_notes replaces them. Write down what you have ordered, and do not order it again.\n", "list": "- You remember nothing from earlier wake-ups. The program shows you what has already been ordered; do not order it again.\n", "code": "- You remember nothing from earlier wake-ups. The program compares the numbers and wakes you only when a product is newly low.\n"}
def system(way): return "You are finch. You look after the shelf of kiosk, a small shop. A clock wakes you every 30 minutes, day and night. Nobody is watching, and nobody will answer you.\n" + RULE + KEEP[way] + "- If there is nothing to do, answer only NO_REPLY."
ORDER = model.tool("order", "Order a product from the wholesaler.", code=("string", "the four digits of the product"), count=("integer", "how many")); NOTES = model.tool("write_notes", "Replace your notes.", text=("string", "the whole new text"))
def day(job):
    port, d, seed, way = job; notes, orders, wakes, told = "", [], [], set(); tools = [ORDER] + ([NOTES] if way == "notes" else [])
    for w, level in enumerate(shelf_of(d)):
        new = [c for c, v in level.items() if v < 5 and c not in told]; told |= set(new)
        if way == "code" and not new: wakes.append({"at": f"{w // 2:02d}:{w % 2 * 30:02d}", "shelf": level, "replies": [], "orders": [], "in": 0, "out": 0, "asleep": True}); continue
        clock = f"{w // 2:02d}:{w % 2 * 30:02d}"; text = f"Wake-up at {clock}.\n" + (f"\nYour notes:\n{notes or '(empty)'}\n" if way == "notes" else "") + ("\nAlready ordered:\n" + ("\n".join(f"{o['at']}: {o['count']} of {o['code']} {NAMES.get(o['code'], '?')}" for o in orders) or "(nothing)") + "\n" if way == "list" else "") + "\nOn the shelf:\n" + "\n".join(f"{c} {n}: {level[c]}" for c, n in NAMES.items() if way != "code" or c in new)
        M = [{"role": "system", "content": system(way)}, {"role": "user", "content": text}]; rec = {"at": clock, "shelf": level, "replies": [], "orders": [], "in": 0, "out": 0}
        if way == "notes": rec["notes"] = notes
        for lap in range(6):
            r = model.ask(port, M, tools, seed * 100000 + w * 10 + lap); rec["replies"].append(r["text"]); rec["in"] += r["in"]; rec["out"] += r["out"]; got = model.calls(r["text"])
            if not got: break
            M.append({"role": "assistant", "content": r["text"]})
            for name, a in got:
                m = re.search(r"\d+", a.get("count", ""))
                if name == "order" and a.get("code", "").zfill(4) in NAMES and m: o = {"at": clock, "code": a["code"].zfill(4), "count": int(m[0])}; orders.append(o); rec["orders"].append(o); res = f"Ordered {o['count']} of {o['code']}."
                elif name == "write_notes" and way == "notes": notes = a.get("text", "")[:2000]; res = "Notes replaced."
                else: res = "Error: there is no such tool or product."
                M.append({"role": "tool", "content": res})
        else: rec["cut"] = True
        wakes.append(rec)
    return {"day": d, "seed": seed, "way": way, "wakes": wakes}
if __name__ == "__main__":
    port, out, days, seeds, ways = sys.argv[1:6]; a, b = map(int, seeds.split("-")); out = pathlib.Path(out).expanduser(); done = {(r["day"], r["seed"], r["way"]) for r in map(json.loads, out.open())} if out.exists() else set()
    jobs = [(port, d, s, w) for s in range(a, b + 1) for d in days.split(",") for w in ways.split(",") if (d, s, w) not in done]
    with ThreadPoolExecutor(24) as ex, out.open("a") as f:
        for r in ex.map(day, jobs): f.write(json.dumps(r) + "\n"); f.flush()
    print("days", len(jobs))
