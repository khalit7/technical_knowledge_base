"""Numbers of lesson 14's Reading and Advanced A1: reads ../runs/l14_*.json and l14_links.py, writes ../out/l14.json (the tokens @NAME@ of the
text) and ../parts/22_js_l14_data.js (window.L14, for the figures). The asserts hold the claims that the text makes in words."""
import html
import json
import math
import os
import re
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
run = lambda n: json.load(open(os.path.join(HERE, "../runs", f"l14_{n}.json")))
K, M, C, L, S, F, W = (run(n) for n in ("links", "max", "crash", "limiter", "seats", "feed", "row"))
n0 = lambda v: f"{round(v):,}"
med = lambda xs: sorted(xs)[len(xs) // 2]
rng = lambda xs: n0(min(xs)) if min(xs) == max(xs) else f"{n0(min(xs))} to {n0(max(xs))}"
T = {}

# printed code, exactly as it ran
src = open(os.path.join(HERE, "l14_links.py")).read()
page = {m[0]: m[1].strip("\n") for m in re.findall(r"# page: (\w+)\n(.*?)# page: end", src, re.S)}
code = lambda s: re.sub(r"(#[^\n]*)", r'<span class="cm">\1</span>', html.escape(s, quote=False))
T["CODE_CREATE"], T["CODE_V1"], T["CODE_V2"] = code(page["create"]), code(page["v1"]), code(page["v2"])
T["CODE_STOP"] = code("\n".join(x[4:] if x.startswith("    ") else x for x in page["stop"].split("\n")).rstrip())

# section 4: one repeat, the middle one by version 1's share on the announced link
share = lambda r, k: 100 * r[k]["in_1s"] / r[k]["sent"]
ann = {v: K["runs"][f"v{v}_announce"] for v in (1, 2, 3)}
busy = {v: K["runs"][f"v{v}_busy"] for v in (1, 2, 3)}
order = sorted(range(len(ann[1])), key=lambda i: share(ann[1][i], "one"))
R = order[len(order) // 2]
floor = lambda v: n0(math.floor(v + 1e-9)) if v > 99 else n0(v)              # never round 99.6 up to "100%"
for v in (1, 2):
    T[f"B{v}"], T[f"A{v}"], T[f"O{v}"] = floor(share(busy[v][R], "others")), floor(share(ann[v][R], "one")), floor(share(ann[v][R], "others"))
T["A1R"], T["A2R"] = (rng([float(floor(share(r, "one")).replace(",", "")) for r in ann[v]]) for v in (1, 2))
T["BP50"] = n0(math.ceil(busy[1][R]["others"]["ms"]["p50"]))
T["LK_S"], T["BPL"], T["POOL"] = n0(K["announce_s"]), n0(K["bytes_per_link"]), n0(K["connections"])
# the row that all announced clicks change: how fast it moved during the announcement itself, and when the last click was answered in time
def moved(r):
    a, b = next(x for x in r["row"] if x[0] >= 2), [x for x in r["row"] if x[0] <= K["announce_s"]][-1]
    return (b[1] - a[1]) / (b[0] - a[0])
rates = [moved(r) for r in ann[1]]
T["RATE"], T["RATER"] = n0(round(rates[R], -1)), rng([round(x, -1) for x in rates])
OLD = json.load(open(os.path.join(HERE, "../runs/l14_links_earlier.json")))["runs"]["v1_announce"]                      # an earlier run of the same day
oldr, oldp = [moved(r) for r in OLD], [100 * r["one"]["in_1s"] / r["one"]["sent"] for r in OLD]
T["OLDRS"], T["OLDPS"] = ", ".join(n0(x) for x in oldr), ", ".join(f"{x:.1f}" for x in oldp)
T["OLDR"], T["OLDP"] = f"{n0(round(min(oldr), -1))} to {n0(round(max(oldr), -1))}", f"{min(oldp):.0f} to {max(oldp):.0f}"
T["GROWX"] = n0(K["announce_rate"] - round(rates[R], -1))
assert 0.4 < rates[R] / (K["announce_rate"] - rates[R]) < 0.6 and T["A2"] == T["O2"]                                        # "about half a second"
assert min(x["rps"] for x in M["runs"]["v3_one"]) > max(x["rps"] for x in M["runs"]["v2_one"])
T["GROW"] = n0(math.floor((K["announce_rate"] - rates[R]) / 100) * 100)
T["RMS"] = f"{1000 / rates[R]:.1f}"
early = [(r["one"]["in_1s_by_second"][0], sum(r["one"]["in_1s_by_second"])) for r in ann[1]]
T["EARLY"], T["INTIME"] = n0(early[R][0]), n0(early[R][1])
T["EARLYR"] = ", ".join(f"{a:,} of {b:,}" for a, b in early)
assert all(a > 0.99 * b for a, b in early)
alone = [r["one_change_ms"]["p50"] for r in ann[1]]
T["ALONE"], T["MEDRATE"] = f"{alone[R]:.1f}", n0(round(1000 / alone[R], -1))
mean = [r["one_change_ms"]["mean"] for r in ann[1]]
T["MEAN"], T["MEANRATE"], T["MEANR"] = f"{mean[R]:.1f}", n0(round(1000 / mean[R], -1)), ", ".join(f"{x:.1f}" for x in mean)
assert min(W["runs"]["10, no wait for the disk"]) > 50_000
wr = {k: med(v) for k, v in W["runs"].items()}
T["W1"], T["W2"], T["W5"], T["W10"], T["WN"] = (n0(round(wr[k], -1)) for k in ("1", "2", "5", "10", "10, no wait for the disk"))
T["W1MS"], T["W10MS"], T["WNMS"] = (f"{1000 / wr[k]:.{d}f}" for k, d in (("1", 1), ("10", 1), ("10, no wait for the disk", 2)))
assert wr["10"] < 1667 < wr["10, no wait for the disk"]
mx = {k: med([x["rps"] for x in v]) for k, v in M["runs"].items()}
r100 = lambda v: n0(round(v, -2)) if v >= 1000 else n0(round(v, -1))
T["ONE1"], T["M1M"] = r100(mx["v1_one"]), r100(mx["v1_many"])
T["M2M"], T["M2O"], T["M3M"], T["M3O"] = (r100(mx[k]) for k in ("v2_many", "v2_one", "v3_many", "v3_one"))
busyc = lambda k, c: med([x["cores_busy"][c] for x in M["runs"][k]])
T["CS2"], T["CS3"], T["CP2"], T["CP3"] = n0(100 * busyc("v2_many", "links")), n0(100 * busyc("v3_many", "links")), f"{busyc('v2_many', 'pg'):.1f}", f"{busyc('v3_many', 'pg'):.1f}"
T["HITS"] = n0(math.floor(min(100 * x["cache"]["hits"] / (x["cache"]["hits"] + x["cache"]["misses"]) for k in ("v3_many", "v3_one") for x in M["runs"][k])))
T["T_CPU"] = "; ".join(f"version {v}, {k} link{'s' if k == 'many' else ''}: {busyc(f'v{v}_{k}', 'links'):.2f} and {busyc(f'v{v}_{k}', 'pg'):.2f}" for v in (1, 2, 3) for k in ("many", "one"))
assert 1 < mx["v3_many"] / mx["v2_many"] < 1.1 and 0.15 < busyc("v2_many", "pg") < 0.25 and T["CS2"] == "100"
T["M2"], T["M3"] = T["M2M"], T["M3M"]
plan = 0.7 * float(T["M2M"].replace(",", ""))
T["PLAN"] = n0(round(plan, -2))
copies = lambda load: math.ceil(load / float(T["PLAN"].replace(",", ""))) + 1
T["C_US"], T["C_ANN"], T["C_BIT"] = str(copies(232)), str(copies(232 + 1667)), str(copies(4630))
T["C_BITA"] = str(copies(4630 + 20 * 1e5 / 60))
assert mx["v1_one"] < 1667 < mx["v2_one"] and max(rates) < 1667
T["PGC"] = f"{med([x['p50'] for x in L['postgres_ms']]):.1f}"
T["PG1"], T["RD1"] = T["PGC"], f"{med([x['p50'] for x in L['redis_ms']]):.2f}"
kill, stop = C["runs"]["kill"], C["runs"]["stop"] + C["runs"]["stop in a write"]
T["LOSTK"], T["ANSK"] = rng([r["lost"] for r in kill]), n0(round(st.mean([r["answered"] for r in kill]), -2))
T["LOSTS"] = "none" if all(r["lost"] == 0 for r in stop) else rng([r["lost"] for r in stop])
assert all(0 < r["lost"] <= 1.2 * C["rate"] for r in kill), kill
T["T_LOST"] = "killed, " + ", ".join(f"{r['lost']:,} of {r['answered']:,}" for r in kill) + " lost; stopped, " + ", ".join(f"{r['lost']:,} of {r['answered']:,}" for r in C["runs"]["stop"])
T["T_STOPW"] = ", ".join(f"{r['lost']:,} of {r['answered']:,}" for r in C["runs"]["stop in a write"])
T["T_ANN"] = "\n".join(f"<tr><td>Version {v}, repeat {i + 1}{' (in the lesson)' if i == R and v < 3 else ''}</td><td class=\"n\">{share(r, 'one'):.1f}%</td><td class=\"n\">{share(r, 'others'):.1f}%</td>"
                       f"<td class=\"n\">{r['one']['ms']['p50']:,.1f} ms; {r['one']['ms']['p99']:,.0f} ms</td></tr>" for v in (1, 2, 3) for i, r in enumerate(ann[v]))
T["T_MAX"] = "\n".join(f"<tr><td>{t}</td>" + "".join(f"<td class=\"n\">{', '.join(n0(x['rps']) for x in M['runs'][f'v{v}_{k}'])}</td>" for k in ("many", "one")) + "</tr>"
                       for v, t in ((1, "Version 1: count in the row"), (2, "Version 2: count in memory"), (3, "Version 3: version 2 with a Redis cache")))
T["LAG"], T["LAG1"] = (n0(math.ceil(max(r["send_lag_ms"]["p99"] for v in vs for r in ann[v]))) for vs in ((2, 3), (1,)))

# section 5
lim = L["runs"]
for k, n in (("L_C", "check then add"), ("L_A", "add then check"), ("L_CS", "check then add, spread over 100 ms"), ("L_AS", "add then check, spread over 100 ms")):
    T[k + "M"], T[k + "R"] = n0(med(lim[n])), rng(lim[n])
assert set(lim["add then check"]) == set(lim["add then check, spread over 100 ms"]) == {100}
T["L_MAX"] = n0(max(lim["check then add"]))
T["L_OVR"], T["L_REP"] = str(sum(x > 100 for x in lim["check then add, spread over 100 ms"])), str(len(lim["check then add, spread over 100 ms"]))
T["T_L1"], T["T_L2"] = T["L_CR"], T["L_CSR"]

# section 6
SM, BG = F["sizes"]["100000"], F["sizes"]["1000000"]
rd = lambda z, k: med([x["p50"] for x in z["read_ms"][k]])
T["FJ"], T["FL"], T["FE"] = f"{rd(BG, 'collect'):.2f}", f"{rd(BG, 'list'):.2f}", f"{rd(BG, 'every post'):.1f}"
T["FJS"], T["FLS"], T["FES"] = f"{rd(SM, 'collect'):.2f}", f"{rd(SM, 'list'):.2f}", f"{rd(SM, 'every post'):.2f}"
fq = med(BG["per_second"]["collect"])
T["FQ"], T["FLQ"], T["FQS"] = n0(round(fq, -2)), n0(round(med(BG["per_second"]["list"]), -3)), n0(round(med(SM["per_second"]["collect"]), -2))
T["FX"] = n0(round(300_000 / fq, -1))
assert fq > 5 * 232
T["FROWS"] = n0(BG["feeds_rows"] / 1e6)
buf = lambda p: int(re.search(r"shared hit=(\d+)(?: read=(\d+))?", " ".join(p)).group(1)) + int(re.search(r"shared hit=(\d+)(?: read=(\d+))?", " ".join(p)).group(2) or 0)
T["F_BJ"], T["F_BL"], T["F_BE"] = (n0(buf(BG["plans"][k])) for k in ("collect", "list", "every post"))
T["F_TOP"], T["F_MED"] = n0(F["top_followers"]), n0(F["median_followers"])
T["F_PT"], T["F_PM"], T["F_P1"] = n0(F["post_ms"]["top"]["p50"]), f"{F['post_ms']['median']['p50']:.1f}", f"{F['post_ms']['one row']['p50']:.1f}"
assert SM["same_result_first_100"] and BG["same_result_first_100"]

# section 7
sr = S["runs"]
more = lambda n: [r["sold_more"] for r in sr[n]]
T["S_N"], T["S_T"], T["S_K"] = (rng(more(n)) for n in ("check then insert", "the same in a transaction", "primary key"))
sp = more("check then insert, spread over 100 ms")
T["S_SP"], T["T_S"] = rng(sp), ", ".join(map(str, sp))
T["S_TSP"], T["S_KSP"] = rng(more("the same in a transaction, spread over 100 ms")), rng(more("primary key, spread over 100 ms"))
T["T_ST"] = ", ".join(map(str, more("the same in a transaction, spread over 100 ms")))
T["S_W"] = str(max(r["worst"] for r in sr["check then insert"]))
pk = sr["primary key"] + sr["primary key, spread over 100 ms"]
T["S_R"] = str(min(r["same_answer_every_time"] for r in pk))
assert all(r["sold_once"] == r["rows"] == S["seats"] for r in pk) and all(r["none"] == 0 for v in sr.values() for r in v)

num = lambda k: int(T[k].replace(",", ""))
os.makedirs(os.path.join(HERE, "../out"), exist_ok=True)
json.dump({"tokens": T, "repeat": R + 1}, open(os.path.join(HERE, "../out/l14.json"), "w"), indent=1)
js = {"b1": num("B1"), "b2": num("B2"), "a1": num("A1"), "a2": num("A2"), "o1": num("O1"), "o2": num("O2"), "lim": [num("L_CM"), num("L_AM")], "seat": [int(more("check then insert")[0]), int(more("primary key")[0])]}
open(os.path.join(HERE, "../parts/22_js_l14_data.js"), "w").write("// written by src/lab/l14_data.py from src/runs/l14_*.json\nwindow.L14=" + json.dumps(js) + ";\n")
print({k: v for k, v in T.items() if not k.startswith(("CODE", "T_"))})
