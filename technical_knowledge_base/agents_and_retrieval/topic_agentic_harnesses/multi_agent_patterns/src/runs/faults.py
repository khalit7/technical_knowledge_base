"""Faults to be found by reading: each is one place in kiosk where the code does not do what RULES.md or its own description says. They are the planted bugs of the world's tasks.
copies() gives the kiosk copies: six faults each, in six different functions, drawn with a fixed seed; 12 copies for the counts, 3 for practice."""
import pathlib, random, sys
W = pathlib.Path(__file__).resolve().parents[3] / "src/world"; sys.path.insert(0, str(W))
import tasks
P = {t["name"]: t["plant"] for t in tasks.T}
# task name: (which edit of its plant, file, function as it should be named)
POOL = {"five-cents": (0, "format_money"), "last-bottle": (0, "Basket.remove"), "closing-time": (0, "is_open"), "best-refund": (0, "best_sellers"), "lost-cent": (0, "share_out"), "half-cent": (0, "divide"), "two-breakfasts": (0, "Bundle.use"), "order-list": (0, "Stock.to_order"),
  "weekend-hours": (0, "parse_hours"), "all-points-gone": (0, "Members.redeem"), "dear-one-free": (0, "MultiBuy.use"), "one-day-week": (0, "next_opening"), "long-names": (0, "line"), "deposit-discount": (0, "PercentOff.use"), "points-for-deposit": (0, "Till.sell"), "mistyped-card": (0, "Till.sell"),
  "drawer-cents": (1, "Till.refund"), "tax-too-high": (0, "tax_by_rate"), "bundle-and-percent": (0, "Bundle.use"), "float-on-receipt": (0, "percent_of"), "search-capitals": (0, "Catalog.search"), "card-with-hyphen": (0, "Members.clean"), "new-on-shelf": (0, "Stock.put_back"), "cash-down": (0, "round_cash"), "points-twice": (0, "Till.sell"), "void-came-back": (0, "read_journal")}
FAULT = {n: dict(name=n, file=P[n][i][0], function=f, right=P[n][i][1], wrong=P[n][i][2]) for n, (i, f) in POOL.items()}
def copies():
    r = random.Random(9); out = []; use = {n: 0 for n in FAULT}
    for k in range(15):
        names = sorted(FAULT, key=lambda n: (use[n], r.random())); picked = []
        for n in names:
            if len(picked) < 6 and all((FAULT[n]["file"], FAULT[n]["function"]) != (FAULT[m]["file"], FAULT[m]["function"]) for m in picked): picked.append(n)
        for n in picked: use[n] += 1
        out.append(dict(name=f"copy{k + 1:02d}", practice=k >= 12, faults=picked))
    return out
def plant(folder, names):
    for n in names:
        f = FAULT[n]; p = pathlib.Path(folder) / f["file"]; s = p.read_text(); assert s.count(f["right"]) == 1, n; p.write_text(s.replace(f["right"], f["wrong"]))
if __name__ == "__main__":
    for c in copies(): print(c["name"], c["practice"], c["faults"])
