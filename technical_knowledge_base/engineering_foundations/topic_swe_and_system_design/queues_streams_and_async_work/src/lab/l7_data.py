"""Write the page's data (parts/22_js_l7_data.js, window.L7) and the prose tokens (out/l7.json) from this page's runs.

Reads src/runs/l7_{inline,claim,crash,lease,retry,backlog}.json (made by l7_runs.py). Every number the Reading tab prints
from a run is a token @NAME@ filled from here by build.sh, so prose, tables and figures cannot drift apart.
Medians of the three repeats unless the name ends in 3 (the three values, "a, b and c")."""
import json
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "..", "runs")
OUT = os.path.join(HERE, "..", "out")
PART = os.path.join(HERE, "..", "parts", "22_js_l7_data.js")


def load(n):
    p = os.path.join(RUNS, f"l7_{n}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def med(xs):
    return st.median(xs)


def f1(x):
    return f"{x:.1f}"


def n0(x):
    return f"{round(x):,}"


def three(xs, fmt=n0):
    xs = [fmt(x) for x in xs]
    return f"{xs[0]}, {xs[1]} and {xs[2]}"


T, D = {}, {}
inl = load("inline")
if inl:
    T["INL_S"] = f1(med([r["client"]["seconds"] for r in inl["long_reply"]]))
    T["ENQ50"] = f"{inl['enqueue_p50_ms']['median']:.2f}"
    T["ENQ99"] = f"{inl['enqueue_p99_ms']['median']:.2f}"
    D["inline"] = {"seconds": [r["client"]["seconds"] for r in inl["long_reply"]],
                   "enq_p50": inl["enqueue_p50_ms"]["median"]}

cl = load("claim")
if cl:
    m = {}
    for key, v in cl["jobs_per_s"].items():
        mode, how, n = key.split(".")
        m.setdefault(f"{mode}.{how}", {})[int(n)] = v["median"]
    names = {"held.wait": "HW", "held.skip": "HS", "lease.wait": "LW", "lease.skip": "LS"}
    for k, p in names.items():
        for n in (1, 2, 4, 8):
            T[f"{p}{n}"] = f1(m[k][n])
    T["HWWAIT8"] = n0(med([r["claim_wait_ms"]["p50"] for r in cl["runs"]
                           if r["mode"] == "held" and not r["skip_locked"] and r["workers"] == 8]))
    _hw8 = [r["claim_wait_ms"] for r in cl["runs"] if r["mode"] == "held" and not r["skip_locked"] and r["workers"] == 8]
    T["HWWAITMEAN8"] = n0(med([x["mean"] for x in _hw8]))
    T["HWWAITMAX8"] = f1(max(x["max"] for x in _hw8) / 1000)
    T["LSWAIT8"] = f1(med([r["claim_wait_ms"]["p50"] for r in cl["runs"]
                           if r["mode"] == "lease" and r["skip_locked"] and r["workers"] == 8]))
    T["LWWAIT8"] = f1(med([r["claim_wait_ms"]["p50"] for r in cl["runs"]
                           if r["mode"] == "lease" and not r["skip_locked"] and r["workers"] == 8]))
    for key, pfx in (("lease", "LW"), ("lease", "LS")):
        sk = pfx == "LS"
        T[f"{pfx}P99_8"] = f1(med([r["claim_wait_ms"]["p99"] for r in cl["runs"]
                                   if r["mode"] == key and r["skip_locked"] == sk and r["workers"] == 8]))
    T["HSX8"] = f1(m["held.skip"][8] / m["held.skip"][1])
    T["HSIDEAL8"] = f1(8 * m["held.skip"][1])
    cap4 = m["lease.skip"][4]
    T["CAP4"] = f1(cap4)
    T["JOBT4"] = f"{4 / cap4:.3f}"
    T["UTIL25"] = n0(100 * 25 / cap4)
    T["BURST_GROW"] = f1(50 - cap4)
    T["SPARE"] = f1(cap4 - 25)
    D["claim"] = {k: [float(f1(m[k][n])) for n in (1, 2, 4, 8)] for k in names}   # rounded as the prose prints them

cr = load("crash")
if cr:
    def col(v, f):
        return [r[f] for r in cr["runs"] if r["variant"] == v]
    for v, p in (("at_most_once", "AMO"), ("at_least_once", "ALO"), ("with_key", "KEY")):
        # the tables show one repeat whole: the one with the median crash count
        mid = sorted([r for r in cr["runs"] if r["variant"] == v], key=lambda r: r["crashes"])[1]
        T[p + "_C"] = n0(mid["crashes"])
        T[p + "_SPENT"] = n0(mid["credits_spent"])
        T[p + "_REPL"] = n0(mid["replies_stored"])
        T[p + "_RP"] = n0(mid["replayed"])
        T[p + "_LOST"] = n0(mid["lost"])
        T[p + "_X"] = n0(mid["extra_charges"])
        T[p + "_LOST3"] = three(col(v, "lost"))
        T[p + "_X3"] = three(col(v, "extra_charges"))
        T[p + "_SPENT3"] = three(col(v, "credits_spent"))
        T[p + "_RP3"] = three(col(v, "replayed"))
        T[p + "_C3"] = three(col(v, "crashes"))
    T["AMO_LOSTS"] = three(col("at_most_once", "lost"))
    T["ALO_XS"] = three(col("at_least_once", "extra_charges"))
    D["crash"] = {v: {"lost": col(v, "lost"), "extra": col(v, "extra_charges"), "crashes": col(v, "crashes")}
                  for v in ("at_most_once", "at_least_once", "with_key")}

le = load("lease")
if le:
    def lc(v, f):
        return [r[f] for r in le["runs"] if r["variant"] == v]
    T["LONGJOBS"] = n0(med(lc("no_heartbeat", "jobs_longer_than_lease")))
    T["NOHB_DUP"] = n0(med(lc("no_heartbeat", "duplicated_jobs")))
    T["NOHB_X"] = n0(med(lc("no_heartbeat", "extra_charges")))
    T["HB_DUP"] = n0(med(lc("heartbeat", "duplicated_jobs")))
    # one repeat for the paragraph (review round 4): the one with the median number of jobs longer than the lease
    _nh = sorted([r for r in le["runs"] if r["variant"] == "no_heartbeat"], key=lambda r: r["jobs_longer_than_lease"])
    _mid = _nh[len(_nh) // 2]
    T["LR_LONG"] = n0(_mid["jobs_longer_than_lease"])
    T["LR_DUP"] = n0(_mid["duplicated_jobs"])
    T["LR_X"] = n0(_mid["extra_charges"])
    T["LR_REST"] = n0(_mid["jobs_longer_than_lease"] - _mid["duplicated_jobs"])
    T["NOHB_DUP3"] = three(lc("no_heartbeat", "duplicated_jobs"))
    T["HB_DUP3"] = three(lc("heartbeat", "duplicated_jobs"))
    D["lease"] = {v: lc(v, "duplicated_jobs") for v in ("no_heartbeat", "heartbeat")}

rt = load("retry")
if rt:
    D["retry"] = {}
    for pol, p in (("now", "NOW"), ("backoff", "BO"), ("jitter", "JIT"), ("equal", "EQ")):
        rs = [r for r in rt["runs"] if r["policy"] == pol]
        T[p + "_DUR"] = n0(med([r["attempts_during_outage"] for r in rs]))
        # the five poison jobs are refused with a 404 before any model call: the model saw the rest
        T[p + "_MODEL"] = n0(med([r["attempts_during_outage"] for r in rs]) - 5)
        T[p + "_ATT"] = n0(med([r["attempts"] for r in rs]))
        T[p + "_DEADX"] = n0(med([r["dead"] - 5 for r in rs]))
        T[p + "_LAST"] = f1(med([r["last_done_after_heal_s"] for r in rs]))
        _l = sorted(r["last_done_after_heal_s"] for r in rs)
        T[p + "_LASTR"] = f"{f1(_l[0])} to {f1(_l[-1])}"     # the range over the three repeats (review round 5)
        mid = sorted(rs, key=lambda r: r["attempts"])[1]
        D["retry"][pol] = {"per_half_s": mid["attempts_per_half_s"][:80], "attempts": mid["attempts"],
                           "dead": mid["dead"] - 5}

bk = load("backlog")
if bk:
    D["backlog"] = {}

    def stats(rs):
        out = []
        for r in rs:
            s = r["samples"]
            dmax = max(x[1] for x in s)
            amax = max(x[4] for x in s)
            # the time after the trouble ended (60 s; 50 s for the slow model) at which the queue was first empty again
            end = 50 if r["scenario"] == "slow_model" else 60
            drain = next((x[0] - end for x in s if x[0] > end and x[1] == 0), None)
            out.append((dmax, amax, drain, r["refused"]))
        return out
    for sc in ("burst", "slow_model", "bounded"):
        rs = [r for r in bk["runs"] if r["scenario"] == sc]
        ss = stats(rs)
        mid = sorted(zip(ss, rs), key=lambda z: z[0][0])[1][1]
        D["backlog"][sc] = {"t": [x[0] for x in mid["samples"]], "depth": [x[1] for x in mid["samples"]],
                            "age": [x[4] for x in mid["samples"]], "refused": mid["refused"]}
        p = {"burst": "B", "slow_model": "S", "bounded": "R"}[sc]
        # the drawn repeat at its depth peak: depth, the oldest job's age then, and the times of both peaks
        dd, aa, tt = D["backlog"][sc]["depth"], D["backlog"][sc]["age"], D["backlog"][sc]["t"]
        k = dd.index(max(dd))
        T[p + "_PK_D"], T[p + "_PK_A"], T[p + "_PK_T"] = n0(dd[k]), f1(aa[k]), n0(tt[k])
        T[p + "_AMAX_T"] = n0(tt[aa.index(max(aa))])
        # a new job's wait at the depth peak, in the drawn repeat: the time until every job waiting or running then
        # was done (the done count from the samples)
        sm = mid["samples"]
        kk = max(range(len(sm)), key=lambda i: sm[i][1])
        target = sm[kk][3] + sm[kk][1] + sm[kk][2]
        T[p + "_NW"] = f1(next(x[0] - sm[kk][0] for x in sm[kk:] if x[3] >= target))
        T[p + "_DMAX"] = n0(med([x[0] for x in ss]))
        T[p + "_AMAX"] = f1(med([x[1] for x in ss]))
        if all(x[2] is not None for x in ss):
            T[p + "_DRAIN"] = n0(med([x[2] for x in ss]))
        T[p + "_REF"] = n0(med([x[3] for x in ss]))
    if cl:
        T["B_DRAIN_PRED"] = n0(med([x[0] for x in stats([r for r in bk["runs"] if r["scenario"] == "burst"])]) / (cap4 - 25))

ac = load("appcrash")
if ac:
    rs = ac["runs"]
    stuck = sum(1 for r in rs if r["retry_after_restart"].get("status") == 409 and r["retry_10s_later"].get("status") == 409
                and r["key_row_without_response"] and r["credits_spent"] == 1 and r["replies_stored"] == 0)
    T["AC_STUCK"] = f"{stuck} of {len(rs)}"

js = load("jitter_sim")
if js:
    eq8 = next(r for r in js["results"] if r["policy"] == "equal" and r["attempts"] == 8)
    T["EQ8_MEAN"] = f1(eq8["mean_s"])
    T["EQ8_D25"] = n0(eq8["dead_pct"]["25"])
    T["EQ8_D30"] = n0(eq8["dead_pct"]["30"])

ox = load("onetx")
if ox:
    S = ox["summary"]
    for v, pfx in (("crash", "OX"), ("pause", "OXP"), ("pause_nochk", "OXN")):
        for f, t in (("crashes", "C"), ("pauses", "PA"), ("stale_rejected", "ST"), ("lost", "LOST"),
                     ("extra_charges", "X"), ("credits_spent", "SPENT"), ("replies_stored", "REPL")):
            T[f"{pfx}_{t}"] = n0(S[f"{v}.{f}"]["median"])
        T[f"{pfx}_X3"] = three([r["extra_charges"] for r in ox["runs"] if r["variant"] == v])
    T["OX_C"] = n0(med([r["crash_where"]["before_tx"] + r["crash_where"]["in_tx"] for r in ox["runs"]
                        if r["variant"] == "crash"]))   # the killer jobs' own crashes left out
    T["OX_C3"] = three([r["crash_where"]["before_tx"] + r["crash_where"]["in_tx"] for r in ox["runs"] if r["variant"] == "crash"])
    T["OXP_ST3"] = three([r["stale_rejected"] for r in ox["runs"] if r["variant"] == "pause"])
    kj = [k for r in ox["runs"] if r["variant"] == "crash" for k in r["killer_jobs"]]
    T["OX_KILL"] = f"{sum(1 for k in kj if k['state'] == 'dead' and k['attempts'] == 8)} of {len(kj)}"

ru = load("reuse")
if ru:
    S = ru["summary"]
    for ack, pfx in (("attempt", "RU_AT"), ("attempt_state", "RU_AS"), ("claim", "RU_CL")):
        T[pfx + "_N"] = n0(S[ack + ".after"]["jobs"] + S[ack + ".during"]["jobs"])
        T[pfx + "_2"] = n0(S[ack + ".after"]["charged_twice"] + S[ack + ".during"]["charged_twice"])
        T[pfx + "_A"] = n0(S[ack + ".after"]["committed_by_stale_A"] + S[ack + ".during"]["committed_by_stale_A"])
if ox:
    T["OX_ALL"] = f"{sum(1 for r in ox['runs'] if r['variant'] == 'crash' and r['credits_spent'] == 1000 and r['replies_stored'] == 1000 and r['lost'] == 0)} of 3"

if bk:
    _tp = []
    for x in bk["runs"]:
        if x["scenario"] == "slow_model":
            S = {q[0]: q for q in x["samples"]}
            _tp.append((S[50.0][3] - S[31.0][3]) / 19)     # jobs done a second while the model was slow (31 to 50 s)
    T["S_TP"] = f1(med(_tp))
    T["S_STAY"] = n0(460 / round(med(_tp), 1))
    T["S_JOB"] = f1(4 / round(med(_tp), 1))

os.makedirs(OUT, exist_ok=True)
json.dump({"tokens": T, "data": D}, open(os.path.join(OUT, "l7.json"), "w"), indent=1)
open(PART, "w").write("// written by src/lab/l7_data.py from src/runs/l7_*.json; do not edit by hand\nwindow.L7="
                      + json.dumps(D, separators=(",", ":")) + ";\n")
print(len(T), "tokens;", ", ".join(sorted(D)))
