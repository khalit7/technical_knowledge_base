"""Write the page's data (parts/22_js_l9_data.js, window.L9) and the prose tokens (out/l9.json) from this page's runs.

Reads src/runs/l9_{pause,stall,policy,failover,split,block,newold}.json (made by l9_runs.py) and the course world's
runs/replica.json. Every number a tab prints from a run is a token @NAME@ filled from here by build.sh. A table or chart
shows one whole repeat, the middle one; a name ending in 3 gives the three repeats' values. Numbers the text states in
words (500 of 500, 20 for 10) are asserted here, so a rerun that changes them stops the build."""
import itertools
import json
import os
import re
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
WORLD = os.path.join(SRC, "..", "..", "src", "world", "runs")


def load(n):
    return json.load(open(os.path.join(SRC, "runs", f"l9_{n}.json")))["runs"]


n0 = lambda x: f"{round(x):,}"
f1 = lambda x: f"{x:.1f}"
f2 = lambda x: f"{x:.2f}"
med = st.median
mid = lambda rs, key: sorted(rs, key=key)[len(rs) // 2]


def three(xs, f=n0):
    a, b, c = [f(x) for x in xs]
    return f"{a}, {b} and {c}"


T, D = {}, {}
# the wait after the write (busy hour), and the same with the primary idle
for rate, p in ((222, ""), (0, "I")):
    rs = [r for r in load("pause") if r["sends_a_second"] == rate]
    m = mid(rs, lambda r: r["stale"]["5"])
    n = m["reads_per_pause"]
    if not p:
        T["PZ_N"], T["PZ_STALE"] = n0(n), n0(m["stale"]["0"])
        T["P5"], T["P10"] = n0(m["stale"]["5"]), n0(m["stale"]["10"])
        assert m["stale"]["20"] == 0
        T["PS_LIST"] = ", ".join(f"{k} ms: {v}" for k, v in m["stale"].items())
        D["pause"] = [[int(k), round(100 * v / n, 1)] for k, v in m["stale"].items()]
    for k in ("0", "5", "10", "20", "50"):
        T[f"PA{p}_{k}"] = three([r["stale"][k] for r in rs])
# the stall
rs = load("stall")
m = mid(rs, lambda r: r["worst_s"])
T["ST_WORST"], T["ST_WORST0"] = f1(m["worst_s"]), n0(m["worst_s"])
assert len({f1(r["worst_s"]) for r in rs}) == 1
T["ST_MIG"], T["ST_END"] = n0(m["migration"]["took_ms"]), n0(m["report"]["ended_s"])
T["ST_ERR"] = m["report"]["error"].split(": ", 1)[1].split("\n")[0]
assert all("conflict with recovery" in r["report"]["error"] for r in rs)
after = [t for t, b in m["series_s_behind_s"] if t > m["report"]["ended_s"] and b < 0.1]
T["ST_CATCH"] = f1(after[0] - m["report"]["ended_s"])
assert after[0] - m["report"]["ended_s"] < 1
D["stall"] = {"rep": [m["report"]["started_s"], m["report"]["ended_s"]], "mig": m["migration"]["started_s"], "pts": m["series_s_behind_s"][::2]}
# where to read
for stalled, p in ((False, "PO"), (True, "PS")):
    rs = [r for r in load("policy") if r["stalled"] == stalled]
    m = mid(rs, lambda r: r["check"]["answered_by_copy"])
    assert all(r["check"]["stale"] == 0 for r in rs)
    for rule in ("copy", "check"):
        x = m[rule]
        T[f"{p}_{rule.upper()}"] = f"{n0(x['stale'])} of {n0(x['reads'])}"
        T[f"{p}_{rule.upper()}_R"] = f"{n0(x['answered_by_copy'])} of {n0(x['reads'])}"
        T[f"{p}_{rule.upper()}3"] = three([r[rule]["stale" if rule == "copy" else "answered_by_copy"] for r in rs])
# kills of a healthy pair
rs = load("failover")
a, s = [r for r in rs if not r["sync"]], [r for r in rs if r["sync"]]
assert all(r["acknowledged_missing"] == 0 for r in rs)
T["FO_N"] = str(len(a))
T["FO_ACK"] = f"{n0(min(r['acknowledged'] for r in rs))} to {n0(max(r['acknowledged'] for r in rs))}"
T["FO_P_MIN"], T["FO_P_MAX"] = str(min(r["in_flight_present"] for r in s)), str(max(r["in_flight_present"] for r in s))
T["FO_IN_ASYNC"] = ", ".join(str(r["in_flight_present"]) for r in a)
T["FO_IN_SYNC"] = ", ".join(str(r["in_flight_present"]) for r in s)
assert all(r["in_flight"] == 4 for r in rs)
# the split brain
assert all(r[k]["accepted"] == 10 and r[k]["balance_after"] == 0 for r in load("split") for k in ("old", "new"))
assert not any(r["cut_off_copy_shows_new_name"] for r in load("split"))
# commit times and the blocked commit
rs = load("block")
for k, t in (("async_ms", "ASYNC"), ("one_sync_ms", "SYNC"), ("any1_both_ms", "ANY"), ("any1_one_stopped_ms", "ANY_DOWN")):
    T[f"CO_{t}"], T[f"CO_{t}3"] = f1(med([r[k]["p50"] for r in rs])), three([r[k]["p50"] for r in rs], f2)
    T[f"CO_{t}_P99"] = f1(med([r[k]["p99"] for r in rs]))
assert all(r["blocked"]["still_waiting"] and r["blocked"]["watched_s"] == 60 for r in rs)
T["BL_REL"] = three([r["blocked"]["released_after_ms"] for r in rs])
# remote_apply
rs = load("newold")
T["NO_N"] = n0(rs[0]["writes"])
T["NO_OLD3"] = three([r["new_on_replica_then_old_on_primary"] for r in rs])
assert all(r["stale_after_commit_returned"] == 0 for r in rs)
# the course world's run (c)
w = json.load(open(os.path.join(WORLD, "replica.json")))
assert w["name"] == "replica"
# quorums: every set of copies that could answer the write, with every set that could answer the read
for wq, rq, want in ((2, 2, (9, 9)), (3, 1, (3, 3)), (1, 2, (6, 9)), (1, 1, (3, 9))):
    pairs = [set(x) & set(y) for x in itertools.combinations(range(3), wq) for y in itertools.combinations(range(3), rq)]
    assert (sum(bool(p) for p in pairs), len(pairs)) == want
# section 5's table: linearizable and sequential from recompute.py's brute force, causal and eventual (by hand) from the figure's script
sys.path.insert(0, SRC)
from histories_def import HIST  # noqa: E402
R = json.load(open(os.path.join(SRC, "recompute_out.json")))
assert R["defs"]["HIST"] == HIST, "run recompute.py"
js = open(os.path.join(SRC, "parts", "32_js_hist.js")).read()
hand = re.findall(r"\{id:'(\w+)'.*?causal:\[(\d).*?ev:\[(\d)", js, re.S)
assert [h[0] for h in hand] == [h["id"] for h in HIST]
WHAT = {
    "ok": 'Ana writes "Trip". Then Ben and Cy read "Trip"',
    "stale": 'Ana writes "Trip", and the write returns. Then Ben reads "New", later "Trip"',
    "overlap": 'While Ana writes "Trip", Ben reads "New", then Cy "Trip"',
    "inversion": 'While Ana writes "Trip", Ben reads "Trip", then Cy "New"',
    "disagree": 'Ana writes "Trip" while Ben writes "Rome". Cy reads "Trip", then "Rome"; Di reads "Rome", then "Trip"',
    "causal": 'Ana writes "Trip". Ben reads it, then writes "Rome". Cy reads "Rome", then "Trip"',
    "own": 'Ana writes "Trip", then reads "New", and later "Trip"'}
title = dict(re.findall(r"\{id:'(\w+)',t:'([^']*)'", js))
cell = lambda ok: "<td>yes</td>" if ok else '<td class="hi">no</td>'
chip = lambda ok: '<span class="verd y">allowed</span>' if ok else '<span class="verd n">forbidden</span>'
rows, main = [], []
for i, (h, c, e) in enumerate(hand, 1):
    v = {"L": R["hist"][h]["lin"], "S": R["hist"][h]["seq"], "C": c != "0", "E": e != "0"}
    T[f"H{i}"] = WHAT[h] + "."
    for m in "LSC":
        T[f"V{i}{m}"] = chip(v[m])
    line = lambda ms: f"<tr><td>{i}</td><td>{title[h]}</td>" + "".join(cell(v[m]) for m in ms) + "</tr>"
    rows.append(line("LSCE"))
    if i <= 4:   # the main line's histories and models
        main.append(line("LCE"))
T["HT_ROWS"] = "\n".join(rows)
T["HT_MAIN"] = "\n".join(main)
assert T["V1C"] == T["V2C"]   # one chip for both in the text
assert R["hist"]["inversion"]["seq"] and [h[1] for h in hand][4] != "0" and all(h[2] != "0" for h in hand)   # said in the text
# the one order for histories 1 and 2 that ignores the clock, found by trying them all


def fits(seq):
    v = 0
    for o in seq:
        if o["f"] == "w":
            v = o["v"]
        elif o["v"] != v:
            return False
    return all(a["p"] != b["p"] or a["s"] < b["s"] for a, b in itertools.combinations(seq, 2))


for k in (1, 2):
    orders = [x for x in itertools.permutations(HIST[k - 1]["ops"]) if fits(x)]
    assert len(orders) == 1
    T[f"HT_SEQ{k}"] = "; ".join(f"{('', 'Ana', 'Ben', 'Cy')[o['p']]} {'writes' if o['f'] == 'w' else 'reads'} \"{('New', 'Trip')[o['v']]}\"" for o in orders[0])
# section 5's table of four ways of reading: src/ways_of_reading.py tries every order of events
WR = json.load(open(os.path.join(SRC, "ways_of_reading.json")))
SHORT = ("old value", "new, then old", "going back", "own write missing")   # histories 1 to 4
for w, x in WR.items():
    can = x["can_happen"]["2_replicas"]
    T["WR_" + w.upper()] = "none" if not can else "all four" if len(can) == 4 else "<br>".join(f"{i} ({SHORT[i - 1]})" for i in can)
    assert x["can_happen"]["2_replicas"] == x["can_happen"]["3_replicas"] and not {2, 3} & set(x["can_happen"]["1_replicas"])
assert [[k for k, v in WR[w]["holds"].items() if v] for w in ("any", "same", "position")] == [[], ["monotonic_reads"], ["read_your_writes"]]
assert WR["position_and_last_read"]["holds"] == {"read_your_writes": True, "monotonic_reads": True, "never_stale": False}
assert all(WR["primary"]["holds"].values()) and WR["position"]["sees_a_change_then_misses_it"]   # said in the text
# the printed code
src = open(os.path.join(HERE, "l9_code.py")).read().split('"""', 2)[2].strip()
T["CODE"] = src.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"tokens": T}, open(os.path.join(SRC, "out", "l9.json"), "w"), indent=1)
open(os.path.join(SRC, "parts", "22_js_l9_data.js"), "w").write("// written by src/lab/l9_data.py from src/runs/l9_*.json\nwindow.L9=" + json.dumps(D, separators=(",", ":")) + ";\n")
if __name__ == "__main__":
    for k, v in T.items():
        if k != "CODE":
            print(k, v)
