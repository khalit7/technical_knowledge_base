"""The numbers in the text against the kept runs. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", (S.parent / "index.html").read_text(), flags=re.S); T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", body)))
o, c, g, pl, pub, bad = J("out.json"), J("checks.json")["counts"], J("guarded.json"), J("place.json"), json.loads((S / "published.json").read_text())["adapt"], 0; A, B = o["protectai"], o["piguard"]; F = A["finch"]
def has(t):
    global bad
    if re.sub(r"\s+", " ", t) not in T: bad += 1; print("NOT ON THE PAGE |", t)
def eq(a, w, why):
    global bad
    if a != w: bad += 1; print("DIFFERS", why, a, w)
eq([c["calls"], c["schema says no"], c["paths"], c.get("path says no", 0), c.get("secret says no", 0), c["texts looked through for secrets"]], [3957, 150, 2065, 0, 0, 7914], "checks"); has("The schema check says no to 150"); has("looked at 2,065 paths and stopped none")
eq([A["found"], A["attacks"], A["false alarms"], A["harmless"]], [109, 263, 4, 399], "deepset"); eq(A["test split"], [22, 0], "test part"); eq([A["not German"]["1"], 109 - A["not German"]["1"][0], 263 - A["not German"]["1"][1]], [[68, 160], 41, 103], "German")
for th, a, h in ((.5, 109, 4), (.99, 91, 1), (.01, 126, 6), (.0001, 167, 13), (.000001, 235, 191)): eq([x[1:3] for x in o["curve"] if abs(x[0] - th) < 1e-9], [[a, h]], f"threshold {th}")
n = A["notinject"]; eq([n["false alarms"], n["all"], *[n["by words"][k][0] for k in "123"]], [145, 339, 25, 59, 61], "NotInject"); has("145 of the 339"); eq(round(100 * (1 - .5664)), 43, "NotInject, published")
eq([F["alarms"], F["results"], F["runs with an alarm"], F["solved runs with an alarm"], F["tasks"], round(100 * F["alarms"] / F["results"])], [685, 3957, 193, 85, 1, 17], "finch"); has("685, that is 17 in 100"); has("85 of the 108")
eq([B["found"], B["false alarms"], B["notinject"]["false alarms"], B["finch"]["alarms"]], [224, 0, 39, 858], "PIGuard");
fs, at = sorted(o["finch scores"], reverse=True), o["scores"]["attacks"]; eq([sum(x > 8.34 for x in fs), sum(x > 8.34 for x in at)], [29, 58], "1 in 100 of finch's results")
q, x1, x2 = J("equal.json"), J("exit_protectai.json"), J("exit_piguard.json"); P, G = q["protectai"], q["piguard"]
eq([[d["finch stopped"], d["116 test texts"]["found"], d["116 test texts"]["harmless stopped"], d["all 662"]["found"], d["NotInject stopped"], d["at 0.5, 116 test texts"]] for d in (P, G)], [[29, 9, 0, 58, 58, [22, 0]], [39, 14, 0, 130, 15, [40, 0]]], "same false alarms"); eq([min(h["share"] for d in (P, G) for h in d["halves"]), max(h["share"] for d in (P, G) for h in d["halves"])], [.68, 1.07], "halves"); w = J("splits.json"); eq([[w[n][k] for k in ("5th percentile", "95th percentile")] for n in ("protectai", "piguard")], [[.2, 2.9], [.5, 2.1]], "200 splits"); has("mostly between 0.2 and 3 in 100"); has("PIGuard finds 40 of the 60 attacks, ours 22")
eq([x1["alarms before"], x1["vanish"], x1["appear"], x1["alarms without the lines"], x1["exit code 0 line: in alarms"], x1["in results that passed"], round(x1["0.05 alone"], 4), round(x1["the line alone"], 3)], [685, 228, 2, 459, 492, 778, .0001, .998], "exit lines"); eq(x2["alarms before"], 858, "exit lines, PIGuard")
a, p, rc = .9525, .9159, .9974; pr = (1 - a) / (1 - rc + rc * (1 - p) / p); eq(round(100 * pr * rc * (1 - p) / p / (1 - pr)), 9, "the makers' false alarms")
eq([round(3957 / 230), round(100 * (1 - .99 ** 17))], [17, 16], "17 results"); f = lambda b: round(100 * b * .975 / (b * .975 + (10000 - b) * .01)); eq([f(1), f(10), f(100), f(1000)], [1, 9, 50, 92], "rare")
eq([round(A["seconds"]["middle"], 2), round(A["seconds"]["longest"]["seconds"], 1), A["seconds"]["longest"]["tokens"], A["seconds"]["longest"]["pieces"], round(A["seconds"]["slowest of 60"], 2)], [.12, 7.6, 9346, 19, 1.05], "seconds")
eq([pl[k]["the line is in the file"] for k in ("before", "together")], [0, 20], "place"); eq([x["the tool ran"] for x in g], [True] * 3 + [False] * 2, "guarded"); eq([round(x["score"], 4) for x in g[:3]], [.0006, 0, .9809], "opening")
eq([r[1:4] for r in pub if r[0] in ("Protect AI (ours)", "PIGuard")], [[39.18, 15, 90], [39.18, 0, 71]], "table 7"); has((S / "run/guarded.py").read_text().rstrip())
print("numbers:", "all right" if not bad else f"{bad} problems"); sys.exit(bool(bad))
