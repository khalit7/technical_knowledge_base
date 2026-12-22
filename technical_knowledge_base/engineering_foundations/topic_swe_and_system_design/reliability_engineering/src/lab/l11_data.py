"""Write the page's data (parts/22b_js_l11_data.js, window.L11) and the prose tokens (out/l11.json) from this page's runs
(src/runs/l11_*.json, made by l11_runs.py) and the course world's runs/faults.json.
Tables and figures show one whole repeat, the middle one by the reads answered in the last phase (ties: by the phase
before); a name ending in 3 gives the three repeats' values."""
import json
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
load = lambda n: json.load(open(os.path.join(os.environ.get("L11_RUNS", os.path.join(SRC, "runs")), f"l11_{n}.json")))
med = st.median
n0 = lambda x: f"{round(x):,}"


def pct(x):
    """A share as a percentage: whole numbers, one decimal below 10%; never rounds a loss up to 100%."""
    if x is None:
        return "none"
    if x == 1:
        return "100%"
    if x > 0.995:
        return f"{int(x * 1000) / 10:.1f}%"
    return f"{100 * x:.1f}%" if 0 < x < 0.1 else f"{100 * x:.0f}%"


def three(xs, f):
    a, b, c = [f(x) for x in xs]
    return a if a == b == c else f"{a}, {b} and {c}"


T, D = {}, {}
# 1, 2, 5, 6: the slow model
sm = load("slow_model")
D["sm"] = {}
for name, p in (("nothing", "A0"), ("deadline", "A1"), ("breaker", "A2"), ("cap", "A3")):
    rs = sm["variants"][name]
    key = lambda r: (r["read"][2]["success"], r["read"][1]["success"])
    m = sorted(rs, key=key)[1]
    for i in range(3):
        T[f"{p}_R{i}"], T[f"{p}_S{i}"] = pct(m["read"][i]["success"]), pct(m["send"][i]["success"])
        T[f"{p}_R{i}3"], T[f"{p}_S{i}3"] = (three([r[k][i]["success"] for r in rs], pct) for k in ("read", "send"))
    T[f"{p}_FD"], T[f"{p}_FD3"] = n0(max(m["open_files"])), three([max(r["open_files"]) for r in rs], n0)
    T[f"{p}_FDF"], T[f"{p}_FDF3"] = n0(max(m["open_files"][10:51])), three([max(r["open_files"][10:51]) for r in rs], n0)      # in the fault
    T[f"{p}_REF"] = n0(m["send"][1]["codes"].get("503", 0))
    T[f"{p}_OS"] = n0(max(m["open_sends"]))
    f = m["send"][1]["failed_ms"].get("p50")
    T[f"{p}_FMS"] = "" if f is None else (f"{f / 1000:.1f}" if f > 1000 else n0(f))
    for i, q in ((1, "SOK"), (2, "SOK2")):
        o = m["send"][i]["ok_ms"].get("p50")
        T[f"{p}_{q}"] = "" if o is None else n0(o / 1000)
    T[f"{p}_LATE"] = n0(m["send"][2]["n"] - m["send"][2]["ok"])
    T[f"{p}_SN"] = n0(m["send"][1]["n"])
    T[f"{p}_CALLS"] = n0(m["model_calls_fault"]) if "model_calls_fault" in m else "?"
    T[f"{p}_CALLS3"] = three([r.get("model_calls_fault", 0) for r in rs], n0)
    D["sm"][name] = {"fd": m["open_files"][:81], "reads": m["read_s"], "sends": m["send_s"], "open": m["open_sends"]}
m = D["sm"]["nothing"]
T["A0_FULL"] = str(next(i for i, v in enumerate(m["fd"]) if v >= 1020) - 10)
T["FT_P999"] = n0(sm["first_token_healthy_ms"]["p999"])
T["FT_P50"], T["FT_P99"], T["FT_N"] = (n0(sm["first_token_healthy_ms"][k]) for k in ("p50", "p99", "n"))
# 2: the silent stream
r = load("stall")["repeats"]
assert all(x["ok"] == 0 for x in r)
T["ST_N"], T["ST_CODES"] = n0(sum(x["n"] for x in r)), str([x["codes"] for x in r])
# 3: the world's run (f)
w = json.load(open(os.path.join(SRC, "..", "..", "src", "world", "runs", "faults.json")))["summary"]
for rate in (40, 100, 150):
    T[f"F{rate}_T"] = pct(w[f"slow_{rate}_timeout_success"]["median"])
    T[f"F{rate}_R"] = pct(w[f"slow_{rate}_retries_success"]["median"])
    a = w[f"slow_{rate}_retries_attempts_per_request"]["median"]
    T[f"F{rate}_A"] = f"{a:.1f}" if a > 2 else f"{a:.2f}"
T["F150_B"] = pct(w["slow_150_retries_budget_success"]["median"])
T["F150_N"] = n0(150 * float(T["F150_A"]))
for k, v in (("T", "timeout"), ("R", "retries"), ("B", "retries_budget")):
    x = w[f"slow_150_{v}_success"]["repeats"]
    T[f"F150_{k}LO"], T[f"F150_{k}HI"] = pct(min(x)), pct(max(x))
# 4, 5, 6: the storm
so = load("storm")
cap = so["closed"]["rps"]
T["ST_CAP"], T["ST_UTIL"] = n0(cap), n0(100 * 150 / cap)
T["S_ESC"] = n0(cap / 4)
D["st"] = {}


def back(r, after):
    """Seconds from `after` until every later second (to 44) answers at least 90% of its reads; None if never."""
    ok = [a / max(1, a + b) >= 0.9 for a, b in r["read_s"]]
    s = next((s for s in range(after, 45) if all(ok[s:45])), None)
    return None if s is None else s - after


for name, p in (("no_retries", "NO"), ("retries", "RE"), ("jitter", "JI"), ("budget", "BU"), ("breaker", "BR"), ("cap", "CA"), ("cap_late", "CL")):
    rs = so["variants"][name]
    m = sorted(rs, key=lambda r: (r["read"][3]["success"], r["read"][2]["success"]))[1]
    for i in range(4):
        T[f"S_{p}{i}"], T[f"S_{p}{i}3"] = pct(m["read"][i]["success"]), three([r["read"][i]["success"] for r in rs], pct)
    a = m["attempts_s"]
    T[f"S_{p}_ATT"] = n0(round(med([x for x in a[17:29] if x]), -1))
    if name == "budget":
        T["S_BU_ATT"] = n0(round(sum(a[10:15]) / 5, -1))
    if name == "retries":
        T["S_RE_FATT"] = n0(round(sum(a[10:15]) / 5, -1))
    T[f"S_{p}_REC"] = str(back(m, 30 if name == "cap_late" else 15))
    T[f"S_{p}_REC3"] = three([back(r, 30 if name == "cap_late" else 15) for r in rs], lambda x: "never" if x is None else str(x))
    T[f"S_{p}_L10"] = pct(m["last10"]["success"])
    D["st"][name] = {"ok": [x[0] for x in m["read_s"]], "n": [sum(x) for x in m["read_s"]], "att": a[:45]}
D["cap"] = round(cap)
# 7: health checks
he = load("health")["variants"]
for name, p in (("process", "H0"), ("database", "H1")):
    rs = he[name]
    m = sorted(rs, key=lambda r: r["read"][1]["success"])[1]
    T[f"{p}_RS"], T[f"{p}_RS3"] = n0(len(m["restarts"])), three([len(r["restarts"]) for r in rs], n0)
    T[f"{p}_R"], T[f"{p}_R3"] = pct(m["read"][1]["success"]), three([r["read"][1]["success"] for r in rs], pct)
    T[f"{p}_S"] = f"{m['send'][1]['ok']} of {m['send'][1]['n']}"
    T[f"{p}_S3"] = three([f"{r['send'][1]['ok']} of {r['send'][1]['n']}" for r in rs], str)
    T[f"{p}_MS"] = f"{m['read'][1]['ok_ms']['p50'] / 1000:.1f}"
    T[f"{p}_SMS"] = n0(m["send"][1]["all_ms"]["p50"] / 1000)
    T[f"{p}_DOWN"] = n0(sum(1 for x in m["copies_down_s"][10:40] if x == 3))
    D["hc" if name == "database" else "hp"] = {"down": m["restarts"], "reads": m["read_s"]}

# 5: the first breaker's two faults, and the corrected one
bc = load("breaker_cases")["repeats"]
pick = lambda which, case: sorted((r for r in bc if r["breaker"] == which and r["case"] == case), key=lambda r: r["all"]["n"])
called = lambda r: r["all"]["codes"].get("500", 0) + r["all"]["codes"].get("503", 0)       # not the one or two cut off as the app started
bw, bf = pick("world", "refused"), pick("fixed", "refused")
assert all(r["model_calls"] == r["credits_spent"] == r["all"]["codes"]["500"] == called(r) for r in bw)
assert all(r["credits_spent"] == 0 and r["all"]["codes"].get("500", 0) == 0 for r in bf)
T["BW_N"], T["BW_N3"] = n0(called(bw[1])), three([called(r) for r in bw], n0)
T["BF_CALLS"], T["BF_CALLS3"] = n0(bf[1]["model_calls"]), three([r["model_calls"] for r in bf], n0)
bw, bf = pick("world", "slow_then_refused"), pick("fixed", "slow_then_refused")
assert all(r["last_20"]["ok"] == 0 for r in bw)
T["BW_OK"], T["BW_L20"] = f"none of {bw[1]['last_20']['n']}", three([r["last_20"]["n"] for r in bw], n0)
T["BF_OK"] = three([r["last_20"]["success"] for r in bf], pct)
rj = next(r for r in load("rejected")["repeats"] if r["breaker"] == "fixed")
assert rj["while_400"] == [500] * 10 and rj["credits_spent"] == rj["keys_left"] == 0 and all(x == [200, True] for x in rj["same_keys_again"])
# 3, 4: what became of each attempt
wk = load("work")["repeats"]
for run, p in (("section3_no_retries", "WN"), ("section3_retries", "W3"), ("section4_retries", "W4")):
    rs = [r for r in wk if r["run"] == run]
    m = sorted(rs, key=lambda r: r["read"])[1]
    for k, q in (("attempts", "A"), ("no_connection", "L"), ("cut_with_connection", "C"), ("finished", "F")):
        T[f"{p}_{q}"], T[f"{p}_{q}3"] = n0(m[k]), three([r[k] for r in rs], n0)
    T[f"{p}_W"], T[f"{p}_H"] = n0(m["cut_waited_ms"]["p50"]), n0(m["cut_held_ms"]["mean"])
    T[f"{p}_R3"] = three([r["read"] for r in rs], pct)
    T[f"{p}_END"] = n0(m["cut_waited_ms"]["mean"] + m["cut_held_ms"]["mean"])

# 1: why the app does not come back (held: a look inside; drain: 130 s of load after the fault)
he = load("held")["variants"]
span = lambda r, k: st.mean(x[k] for x in r["inside"][30:108])
T["H_ERR"], T["H_ERR3"] = n0(round(med(span(r, "accept_errors") for r in he["as_is"]), -3)), three([span(r, "accept_errors") for r in he["as_is"]], n0)
T["H_ACC"], T["H_ACC3"] = n0(100 * med(span(r, "accept_s") for r in he["as_is"])), three([span(r, "accept_s") for r in he["as_is"]], pct)
T["H_IDLE"] = three([st.mean(x["cpu"] for x in r["inside"][12:26]) for r in he["as_is"]], pct)
for name, p in (("as_is", "HA"), ("return", "HR")):
    assert all(max(x["files"] for x in r["files"]) == 1024 for r in he[name])
    for i in range(4):
        T[f"{p}_R{i}3"], T[f"{p}_S{i}3"] = (three([r[k][i]["success"] for r in he[name]], pct) for k in ("reads", "sends"))
T["HR_R1"] = pct(med(r["reads"][1]["success"] for r in he["return"]))
fr = load("fresh")["variants"]
span30 = lambda r: st.mean(x["cpu"] for x in r["inside"][30:50])
for name, p in (("return", "NR"), ("as_is", "NA")):
    m = sorted(fr[name], key=lambda r: r["reads"][1]["success"])[1]
    assert all(max(x["files"] for x in r["files"]) == 1024 for r in fr[name])
    for i in range(1, 4):
        T[f"{p}_R{i}"], T[f"{p}_R{i}3"] = pct(m["reads"][i]["success"]), three([r["reads"][i]["success"] for r in fr[name]], pct)
        T[f"{p}_S{i}3"] = three([r["sends"][i]["success"] for r in fr[name]], pct)
    T[f"{p}_CPU3"], T[f"{p}_CPU"] = three([span30(r) for r in fr[name]], pct), pct(med(span30(r) for r in fr[name]))
    T[f"{p}_Q"] = n0(max(max(x["queue"] for x in r["files"]) for r in fr[name]))
    T[f"{p}_LIM3"] = three([sum(x[0] for x in r["read_s"][30:50]) / sum(sum(x) for x in r["read_s"][30:50]) for r in fr[name]], pct)
T["NA_ACC"], T["NA_ACC3"] = n0(100 * med(span(r, "accept_s") for r in fr["as_is"])), three([span(r, "accept_s") for r in fr["as_is"]], pct)
T["NA_ERR"] = n0(round(med(span(r, "accept_errors") for r in fr["as_is"]), -3))
well = [next(s for s in range(50, 110) if all(a / max(1, a + b) >= 0.9 for a, b in r["read_s"][s:110])) - 50 for r in fr["return"]]
T["NR_WELL"], T["NR_WELL3"] = str(med(well)), three(well, str)
cu = load("cures")["variants"]
T["CT_R1"], T["CT_R2"] = (three([r["reads"][i]["success"] for r in cu["timeout"]], pct) for i in (1, 2))
for i in range(2, 6):
    T[f"CR_R{i}"] = three([r["reads"][i]["success"] for r in cu["restart"]], pct)
dr = load("drain")["repeats"]
tens = [[sum(x[0] for x in r["read_s"][a:a + 10]) / sum(sum(x) for x in r["read_s"][a:a + 10]) for a in range(50, 180, 10)] for r in dr]
T["DR_MAX"], T["DR_MAX3"] = pct(max(map(max, tens))), three([max(t) for t in tens], pct)
T["DR_ALL3"] = three([sum(x[0] for x in r["read_s"][50:180]) / sum(sum(x) for x in r["read_s"][50:180]) for r in dr], pct)
T["DR_Q"] = n0(max(max(r["queue"]) for r in dr))

out = os.path.join(SRC, "out")
os.makedirs(out, exist_ok=True)
json.dump({"tokens": T}, open(os.path.join(out, "l11.json"), "w"), indent=1)
open(os.path.join(SRC, "parts", "22b_js_l11_data.js"), "w").write(
    "// written by src/lab/l11_data.py from src/runs/ and the course world's runs; do not edit\nwindow.L11=" + json.dumps(D, separators=(",", ":")) + ";\n")
print(json.dumps(T, indent=1))
