"""l5_numbers.py: every number lesson 5 shows, from the course world (numbers.json, runs/vllm_chunk.json) and this lesson's
runs (../runs/l5_*.json, written by l5_vllm.py). Writes ../out/l5.json (all of it, for checks) and ../parts/22_js_sl_data.js
(window.SL, what the page's figures draw). Run by build.sh; CPU only, seconds.

Conventions: percentiles with linear interpolation (numpy's default, as serve_lib.pct); medians over 3 repeats where a run
has repeats, with spread = (max - min) / median; times in ms unless named.
"""
import json, math, os, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.abspath(os.path.join(SRC, "..", "..", "src", "world"))
RUNS = os.path.join(SRC, "runs")

# the desk's constants (world README: the counting rule, the bench)
PROMPT_GFLOP = 13.05          # per prompt token (multiplied weights minus the output layer, x 2)
DECODE_GFLOP = 14.14          # per answer token
PEAK_TFLOPS = 220.7           # the bench's bf16 matmul (8192)
LAYERS, QHEADS, HEAD = 28, 28, 128


def pct(v, p):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None
    k = (len(v) - 1) * p / 100
    f = math.floor(k)
    c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def med(vals):
    v = [x for x in vals if x is not None]
    m = statistics.median(v)
    return {"median": m, "spread": (max(v) - min(v)) / m if m else None, "values": v}


def load(name):
    p = os.path.join(RUNS, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else None


def r(x, d=1):
    return None if x is None else round(x, d)


OUT = {}
NUM = json.load(open(os.path.join(WORLD, "numbers.json")))


def W(key):
    """A canonical number by its numbers.json key (flat keys; the value under "value")."""
    return NUM[key]["value"]


# ------------------------------------------------------------------ 1-2: the stall and chunked prefill (world run)
world = {k: W(k) for k in ["vllm.chunk.on.chat.itl_median", "vllm.chunk.on.chat.itl_p99", "vllm.chunk.on.chat.itl_max",
                           "vllm.chunk.on.docs.ttft_median", "vllm.chunk.off.chat.itl_median", "vllm.chunk.off.chat.itl_p99",
                           "vllm.chunk.off.chat.itl_max", "vllm.chunk.off.docs.ttft_median", "vllm.chunk.on.chat.tpot_median",
                           "vllm.chunk.off.chat.tpot_median"]}
OUT["world_chunk"] = world
ch = json.load(open(os.path.join(WORLD, "runs", "vllm_chunk.json")))
# section 1: the chat answers' TPOT with chunking off falls in two groups. The run keeps 6 of the first 16 streams; the
# second group's mean follows from the summary's mean over all 32: (32 x mean - 16 x first group) / 16.
_r0 = ch["runs"]["off"]["repeats"][0]
_kept = _r0["loads"]["chat"]["requests"]
_first = [(c[-1][0] - c[0][0]) / (len(c) - 1) for c in (r["chunks_ms"] for r in _kept)]
_n = _r0["loads"]["chat"]["summary"]["tpot_ms"]["n"]
_mean = _r0["loads"]["chat"]["summary"]["tpot_ms"]["mean"]
OUT["tpot_groups"] = {"first_kept_sent_s": [r["sent_ms"] / 1e3 for r in _kept],
                      "first_kept_end_s": max(r["chunks_ms"][-1][0] for r in _kept) / 1e3,
                      "first_group_tpot_ms": statistics.median(_first),
                      "second_group_tpot_ms": (_n * _mean - _n / 2 * statistics.median(_first)) / (_n / 2),
                      "median_all_ms": _r0["loads"]["chat"]["summary"]["tpot_ms"]["median"],
                      "docs_sent_s": [r["sent_ms"] / 1e3 for r in _r0["loads"]["docs"]["requests"]]}
doc_tokens = ch["runs"]["off"]["repeats"][0]["loads"]["docs"]["summary"]["in_tokens"] / 4
OUT["doc_tokens"] = doc_tokens
n = doc_tokens
lin = n * PROMPT_GFLOP * 1e9
att = 2 * n * n * HEAD * QHEADS * LAYERS             # causal attention: QK^T and AV, 2 FLOP per multiply-add, half the square
OUT["stall_model"] = {"linear_tflop": lin / 1e12, "linear_ms": lin / PEAK_TFLOPS / 1e9, "attention_tflop": att / 1e12,
                      "attention_ms": att / PEAK_TFLOPS / 1e9, "both_ms": (lin + att) / PEAK_TFLOPS / 1e9}
# one budget step with chunked prefill: 16 decodes + (2048 - 16) prompt tokens; attention of the piece against the document so far
c = 2048 - 16
pieces = []
o = 0
while o < n:
    k = min(c, n - o)
    a = 4 * k * (o + k / 2) * HEAD * QHEADS * LAYERS
    pieces.append({"offset": o, "tokens": k, "linear_ms": (k * PROMPT_GFLOP + 16 * DECODE_GFLOP) * 1e9 / PEAK_TFLOPS / 1e9,
                   "attention_ms": a / PEAK_TFLOPS / 1e9})
    o += k
OUT["chunk_pieces"] = pieces
# the token streams for the figures: rep 0, 6 chat streams, the documents' send and first-token times
fig = {}
for mode in ("off", "on"):
    rep = ch["runs"][mode]["repeats"][0]
    st = [[round(t) for t, _ in q["chunks_ms"]] for q in rep["loads"]["chat"]["requests"][:6]]
    docs = [[round(q["sent_ms"]), round(q["chunks_ms"][0][0])] for q in rep["loads"]["docs"]["requests"]]
    fig[mode] = {"streams": st, "docs": docs}
OUT["gaps_fig"] = {m: {"docs": fig[m]["docs"]} for m in fig}
# tokens each shown stream received while the four documents were read (first sent to last first token)
for m in fig:
    a, b = fig[m]["docs"][0][0], fig[m]["docs"][-1][1]
    OUT["gaps_fig"][m]["window_ms"] = [a, b]
    OUT["gaps_fig"][m]["tokens_in_window"] = [sum(1 for t in st if a <= t <= b) for st in fig[m]["streams"]]

# ------------------------------------------------------------------ 3: the budget sweep
bud = load("l5_budget")
budget_rows = []
if bud:
    for b, run in bud["runs"].items():
        reps = run["repeats"]
        budget_rows.append({"budget": int(b),
                            "gap_median": med([x["chat"]["itl_ms"]["median"] for x in reps]),
                            "gap_p99": med([x["chat"]["itl_ms"]["p99"] for x in reps]),
                            "gap_max": med([x["chat"]["itl_ms"]["max"] for x in reps]),
                            "doc_ttft": med([x["docs"]["ttft_ms"]["median"] for x in reps]),
                            "chat_tpot": med([x["chat"]["tpot_ms"]["median"] for x in reps]),
                            "chat_tok_s": med([x["chat"]["out_tok_s"] for x in reps])})
budget_rows.append({"budget": 2048, "world": True, "gap_median": {"median": world["vllm.chunk.on.chat.itl_median"]},
                    "gap_p99": {"median": world["vllm.chunk.on.chat.itl_p99"]}, "gap_max": {"median": world["vllm.chunk.on.chat.itl_max"]},
                    "doc_ttft": {"median": world["vllm.chunk.on.docs.ttft_median"]},
                    "chat_tpot": {"median": world["vllm.chunk.on.chat.tpot_median"]}})
budget_rows.append({"budget": 16384, "off": True, "world": True, "gap_median": {"median": world["vllm.chunk.off.chat.itl_median"]},
                    "gap_p99": {"median": world["vllm.chunk.off.chat.itl_p99"]}, "gap_max": {"median": world["vllm.chunk.off.chat.itl_max"]},
                    "doc_ttft": {"median": world["vllm.chunk.off.docs.ttft_median"]},
                    "chat_tpot": {"median": world["vllm.chunk.off.chat.tpot_median"]}})
budget_rows.sort(key=lambda x: (x["budget"], bool(x.get("off"))))
# arithmetic per budget: pieces of the document, the arithmetic of the longest piece (the last full one attends to the most)
for x in budget_rows:
    B = 16384 if x.get("off") else x["budget"]
    c = n if x.get("off") else B - 16
    o, best, k_pieces = 0, 0, 0
    while o < n:
        k = min(c, n - o)
        t = ((k * PROMPT_GFLOP + 16 * DECODE_GFLOP) * 1e9 + 4 * k * (o + k / 2) * HEAD * QHEADS * LAYERS) / PEAK_TFLOPS / 1e9
        best, o, k_pieces = max(best, t), o + k, k_pieces + 1
    x["pieces"], x["longest_piece_arith_ms"] = k_pieces, best
    x["arith_share_of_longest"] = best / x["gap_max"]["median"]
# the document's extra time per extra piece, against the 2,048 run's six pieces
ref = next(x for x in budget_rows if x["budget"] == 2048 and not x.get("off"))
for x in budget_rows:
    dp = x["pieces"] - ref["pieces"]
    x["doc_extra_ms_per_extra_piece"] = (x["doc_ttft"]["median"] - ref["doc_ttft"]["median"]) / dp if dp > 0 else None
OUT["budget"] = budget_rows

# ------------------------------------------------------------------ 5-8: open loop sweep, Little's law, goodput
TARGET = {"ttft_ms": 500.0, "tpot_ms": 30.0}           # MLPerf v5.1 Llama3.1-8B interactive category (src/inputs)
TARGET_CONV = {"ttft_ms": 2000.0, "tpot_ms": 100.0}    # MLPerf v5.1 Llama3.1-8B conversational category
open_rows = []
for rate in (2, 4, 8, 12, 14, 15, 16, 18):
    d = load(f"l5_open_r{rate}")
    if not d:
        continue
    per = []
    for rep in d["repeats"]:
        q = [x for x in rep["requests"] if x[1] is not None]
        sent = [x[0] for x in rep["requests"]]
        dur = rep["duration_s"]
        ttft = [x[1] for x in q]
        tpot = [x[4] for x in q]
        e2e = [x[2] for x in q]
        good = sum(1 for x in q if x[1] <= TARGET["ttft_ms"] and x[4] is not None and x[4] <= TARGET["tpot_ms"])
        good_c = sum(1 for x in q if x[1] <= TARGET_CONV["ttft_ms"] and x[4] is not None and x[4] <= TARGET_CONV["tpot_ms"])
        g = rep["gauges"]                       # [t, running, waiting, kv] over the whole run (t from the run's start)
        inside = [(x[1] or 0) + (x[2] or 0) for x in g if x[0] >= 0 and x[0] <= dur]
        L = statistics.fmean(inside) if inside else None
        lam = len(q) / dur                      # completed / whole window, drain included
        Wm = statistics.fmean(e2e) / 1e3
        arr = (max(sent) - min(sent)) if sent else None
        per.append({"offered": len(sent) / (max(sent) if max(sent) else 1), "served_req_s": lam,
                    "out_tok_s": rep["summary"]["out_tok_s"], "ttft_p50": pct(ttft, 50), "ttft_p90": pct(ttft, 90),
                    "ttft_p99": pct(ttft, 99), "tpot_p50": pct(tpot, 50), "tpot_p99": pct(tpot, 99),
                    "e2e_mean_s": Wm, "duration_s": dur, "arrival_window_s": arr,
                    "good_req_s": good / dur, "good_share": good / len(q), "good_conv_req_s": good_c / dur,
                    "good_conv_share": good_c / len(q),
                    "L_gauges": L, "lambda_W": lam * Wm, "running_max": max((x[1] or 0) for x in g),
                    "waiting_max": max((x[2] or 0) for x in g), "running_mean": statistics.fmean([(x[1] or 0) for x in g if x[0] <= dur])})
    row = {"rate": rate}
    for k in per[0]:
        row[k] = med([p[k] for p in per])
    open_rows.append(row)
OUT["open"] = open_rows
# capacity beyond the knee: completions per second between 20 s and 60 s of the runs at 16 and 18 a second
# (the batch already full, arrivals still coming); and the mean waiting count and queue wait (Little's law on the queue)
cap = []
for rate in (16, 18):
    d = load(f"l5_open_r{rate}")
    for rep in (d or {}).get("repeats", []):
        ends = [x[0] + x[2] / 1e3 for x in rep["requests"] if x[2] is not None]
        cap.append(sum(1 for t in ends if 20 <= t < 60) / 40)
OUT["capacity_mid40"] = {"values": cap, "min": min(cap), "max": max(cap), "median": med(cap)["median"]} if cap else None
for row in open_rows:
    d = load(f"l5_open_r{row['rate']}")
    wq = []
    for rep in d["repeats"]:
        g = [x for x in rep["gauges"] if x[0] <= rep["duration_s"]]
        lam = sum(1 for q in rep["requests"] if q[1] is not None) / rep["duration_s"]
        m = statistics.fmean([x[2] or 0 for x in g])
        wq.append({"waiting_mean": m, "queue_wait_ms": m / lam * 1e3})
    row["waiting_mean"] = med([w["waiting_mean"] for w in wq])
    row["queue_wait_ms_little"] = med([w["queue_wait_ms"] for w in wq])
OUT["target"], OUT["target_conv"] = TARGET, TARGET_CONV

c256 = load("l5_open_closed256")
if c256:
    q = [x for x in c256["run"]["requests"] if x[1] is not None]
    q.sort(key=lambda x: x[0])
    first = q[:256]
    rest = q[256:]
    OUT["closed256"] = {"ttft_p50": pct([x[1] for x in q], 50), "ttft_p99": pct([x[1] for x in q], 99),
                        "first_wave_ttft_p50": pct([x[1] for x in first], 50), "first_wave_ttft_max": max(x[1] for x in first),
                        "rest_ttft_p50": pct([x[1] for x in rest], 50), "rest_ttft_p99": pct([x[1] for x in rest], 99),
                        "rest_ttft_max": max(x[1] for x in rest), "n": len(q),
                        "share_first_wave_in_top1pct": None}
    top = sorted(q, key=lambda x: -x[1])[:max(1, len(q) // 100)]
    OUT["closed256"]["share_first_wave_in_top1pct"] = sum(1 for x in top if x in first) / len(top)
    # thin scatter for the figure: every request's send time (s) and first token (ms)
    OUT["closed256_scatter"] = [[round(x[0], 2), round(x[1])] for x in q]

# the same Poisson arrivals with 16-token prompts: is the rise in TPOT the arriving prompts' prefill?
sh = load("l5_short")
if sh:
    OUT["short"] = {}
    for rate, reps in sh["rates"].items():
        per = []
        for rep in reps:
            q = [x for x in rep["requests"] if x[1] is not None]
            g = [x for x in rep["gauges"] if x[0] <= rep["duration_s"]]
            per.append({"tpot_p50": pct([x[4] for x in q if x[4]], 50), "tpot_p99": pct([x[4] for x in q if x[4]], 99),
                        "ttft_p99": pct([x[1] for x in q], 99), "served_req_s": len(q) / rep["duration_s"],
                        "running_mean": statistics.fmean([x[1] or 0 for x in g]), "waiting_max": max((x[2] or 0) for x in g)})
        OUT["short"][rate] = {k: med([p[k] for p in per]) for k in per[0]}
# when requests waited, how many ran (and how full the KV cache was): waiting for places or for budget?
for row in open_rows:
    d = load(f"l5_open_r{row['rate']}")
    g = [x for rep_ in d["repeats"] for x in rep_["gauges"] if (x[2] or 0) > 0]
    row["running_when_waiting"] = [min(x[1] for x in g), max(x[1] for x in g), len(g)] if g else None
    row["kv_max"] = max((x[3] or 0) for rep_ in d["repeats"] for x in rep_["gauges"])
# prefill share of each second: arriving prompt tokens x 13.05 GFLOP at 220.7 TFLOP/s (a floor: the arithmetic only)
for row in open_rows:
    row["prefill_share_floor"] = row["rate"] * 512 * PROMPT_GFLOP * 1e9 / (PEAK_TFLOPS * 1e12)

# the same workload with evenly spaced arrivals (gap 1/rate): how much of the knee is chance bunching?
# Also each Poisson repeat's realised rate (requests sent / last send time), since a 60 s Poisson run is not exactly its rate.
ev = load("l5_even")
if ev:
    OUT["even"] = {}
    for rate, reps in ev["rates"].items():
        per = []
        for rep in reps:
            q = [x for x in rep["requests"] if x[1] is not None]
            g = rep["gauges"]
            good = sum(1 for x in q if x[1] <= TARGET["ttft_ms"] and x[4] is not None and x[4] <= TARGET["tpot_ms"])
            per.append({"ttft_p50": pct([x[1] for x in q], 50), "ttft_p99": pct([x[1] for x in q], 99),
                        "tpot_p50": pct([x[4] for x in q], 50), "tpot_p99": pct([x[4] for x in q], 99),
                        "good_share": good / len(q), "waiting_max": max((x[2] or 0) for x in g),
                        "running_20_40": statistics.fmean([x[1] or 0 for x in g if 20 <= x[0] < 40]),
                        "running_25_40": [min(x[1] for x in g if 25 <= x[0] < 40), max(x[1] for x in g if 25 <= x[0] < 40)],
                        "running_55_60": statistics.fmean([x[1] or 0 for x in g if 55 <= x[0] < 60]),
                        "running_minmax_20_60": [min(x[1] for x in g if 20 <= x[0] < 60), max(x[1] for x in g if 20 <= x[0] < 60)]})
        OUT["even"][rate] = {k: (med([p[k] for p in per]) if not isinstance(per[0][k], list) else
                                 [min(p[k][0] for p in per), max(p[k][1] for p in per)]) for k in per[0]}
for row in open_rows:
    d = load(f"l5_open_r{row['rate']}")
    row["realised_rates"] = [len(rep["requests"]) / max(x[0] for x in rep["requests"]) for rep in d["repeats"]]
    row["running_minmax_20_60"] = [min(x[1] for rep in d["repeats"] for x in rep["gauges"] if 20 <= x[0] < 60),
                                   max(x[1] for rep in d["repeats"] for x in rep["gauges"] if 20 <= x[0] < 60)]

# at 14 a second: the backlog below the cap, per repeat: running maximum, median TPOT of requests sent in 0-10 s and 40-50 s
d14 = load("l5_open_r14")
if d14:
    OUT["backlog14"] = [{"running_max": max((x[1] or 0) for x in rep["gauges"]),
                         "tpot_sent_0_10": statistics.median([x[4] for x in rep["requests"] if x[4] and x[0] < 10]),
                         "tpot_sent_40_50": statistics.median([x[4] for x in rep["requests"] if x[4] and 40 <= x[0] < 50])}
                        for rep in d14["repeats"]]

# the arithmetic floor for TPOT under these arrivals: each second holds the arriving prompts' prefill (prefill_share_floor);
# the rest is decode steps at lesson 3's measured step cost for the mean number running (linear interpolation in B between
# its measured batch sizes, lesson 3's src/out/l3.json "decode"), so a stream gets a token every step / (1 - share).
L3 = json.load(open(os.path.join(SRC, "..", "..", "continuous_batching", "src", "out", "l3.json")))["decode"]
L3B = sorted((int(k), v["step"]) for k, v in L3.items())


def step_at(b):
    b = max(b, L3B[0][0])
    for (b0, s0), (b1, s1) in zip(L3B, L3B[1:]):
        if b0 <= b <= b1:
            return s0 + (s1 - s0) * (b - b0) / (b1 - b0)
    return L3B[-1][1]


for row in open_rows:
    st_ = step_at(row["running_mean"]["median"])
    row["tpot_floor_ms"] = st_ / (1 - row["prefill_share_floor"]) if row["prefill_share_floor"] < 1 else None
    row["tpot_floor_step_ms"] = st_
    row["tpot_floor_share_of_measured"] = row["tpot_floor_ms"] / row["tpot_p50"]["median"] if row["tpot_floor_ms"] else None

# step times at the cap, rebuilt from the client's token arrivals (runs/l5_steps.json): each interval between two arrival
# clusters is the step that ends with the later cluster; it carried a prompt if that cluster holds a first token.
# Only steps with the batch full (vLLM's running gauge at 250 or more; the closed loop's 256 users keep it full by
# construction, though its gauge dips as a wave ends), and only clusters of 200 to 300 arrivals.
stp = load("l5_steps")
if stp:
    OUT["steps"] = {}
    for name, v in stp["runs"].items():
        rows = v["steps"]
        gts = [(g[0], g[1] or 0) for g in v["gauges"]]

        def full(t):                                    # vLLM's running gauge at the last poll before t (every 0.25 s)
            before = [x for x in gts if x[0] <= t]
            return before and before[-1][1] >= 250
        ok = lambda x: 200 <= x[1] <= 300               # one step's arrivals (a few clusters merge two steps or split one)
        pairs = [((b[0] - a[0]) * 1e3, b) for a, b in zip(rows, rows[1:])
                 if ok(a) and ok(b) and (name == "closed256" or full(b[0]))]   # the closed loop holds 256 by construction
        by = {}
        for t, b in pairs:
            by.setdefault(str(min(b[2], 4)), []).append(t)
        mean = statistics.fmean([t for t, _ in pairs])
        OUT["steps"][name] = {"n": len(pairs), "share_with_prompt": sum(1 for _, b in pairs if b[2] > 0) / len(pairs),
                              "mean_ms": mean, "by_prompts": {k: {"n": len(x), "median_ms": statistics.median(x),
                                                                  "mean_ms": statistics.fmean(x)} for k, x in sorted(by.items())},
                              "prompts_per_prompt_step": statistics.fmean([b[2] for _, b in pairs if b[2] > 0]),
                              "arrivals_per_step": statistics.fmean([b[1] for _, b in pairs]),
                              "completions_per_s_from_steps": statistics.fmean([b[1] for _, b in pairs]) / 256 * 1000 / mean,
                              "completions_per_s_window": v["completions_per_s_window"], "window_s": v["window_s"],
                              # every token delivered in the window, per second, over the 256 tokens each request takes
                              "req_s_from_tokens": sum(x[1] for x in rows) / (rows[-1][0] - rows[0][0]) / 256}
    # one model for all three: a step costs the decodes alone, plus about one prompt's arithmetic (in steady state one request
    # enters per step), plus a fixed extra cost for each step that carries a prompt; fitted by least squares on the means
    xs = [OUT["steps"][k]["share_with_prompt"] for k in OUT["steps"]]
    ys = [OUT["steps"][k]["mean_ms"] for k in OUT["steps"]]
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    OUT["steps_fit"] = {"intercept_ms": my - slope * mx, "per_share_ms": slope,
                        "max_resid_ms": max(abs(y - (my - slope * mx + slope * x)) for x, y in zip(xs, ys))}
    # the evenly spaced ceiling: completions a second between 30 and 65 s of the runs at 15 a second (batch full from 30 s)
    if ev:
        c = []
        for rep in ev["rates"]["15"]:
            ends = [x[0] + x[2] / 1e3 for x in rep["requests"] if x[2] is not None]
            c.append(sum(1 for t in ends if 30 <= t < 65) / 35)
        OUT["even_ceiling"] = {"values": c, "min": min(c), "max": max(c), "median": statistics.median(c)}
    OUT["steps_prompt_arith_ms"] = 512 * PROMPT_GFLOP * 1e9 / (PEAK_TFLOPS * 1e12) * 1e3

# the closed loop at 64 users with every request: do users send in bunches? (lockstep)
wv = load("l5_wave")
if wv:
    OUT["wave"] = {}
    for k in ("closed64", "open_same_rate"):
        q = sorted([x for x in wv[k]["requests"] if x[1] is not None], key=lambda x: x[0])
        sent = [x[0] for x in q]
        # bunching: the share of requests sent within 100 ms of the 10th request before them
        bunched = sum(1 for i in range(10, len(sent)) if sent[i] - sent[i - 10] < 0.1) / max(1, len(sent) - 10)
        OUT["wave"][k] = {"n": len(q), "req_s": len(q) / wv[k]["duration_s"], "ttft_p50": pct([x[1] for x in q], 50),
                          "ttft_p99": pct([x[1] for x in q], 99), "tpot_p50": pct([x[4] for x in q if x[4]], 50),
                          "share_10_within_100ms": bunched}
    OUT["wave_scatter"] = [[round(x[0], 2), round(x[1])] for x in wv["closed64"]["requests"] if x[1] is not None]
    q = sorted([x for x in wv["closed64"]["requests"] if x[1] is not None], key=lambda x: x[0])
    first, later = q[:64], q[64:]
    OUT["wave"]["closed64"].update({"first_wave_ttft_max": max(x[1] for x in first),
                                    "over_1s": sum(1 for x in q if x[1] > 1000),
                                    "over_1s_in_first_wave": sum(1 for x in first if x[1] > 1000),
                                    "later_ttft_p99": pct([x[1] for x in later], 99), "later_ttft_max": max(x[1] for x in later),
                                    "first_wave_prompt_tokens": 64 * 512, "budget_steps": 64 * 512 / 2048,
                                    "ms_per_step": max(x[1] for x in first) / (64 * 512 / 2048),
                                    "later_ttft_p50": pct([x[1] for x in later], 50),
                                    "later_span_min_s": min(max(x[0] for x in later[i:i + 64]) - min(x[0] for x in later[i:i + 64]) for i in range(0, len(later), 64)),
                                    "later_span_max_s": max(max(x[0] for x in later[i:i + 64]) - min(x[0] for x in later[i:i + 64]) for i in range(0, len(later), 64))})

# ------------------------------------------------------------------ 9: coordinated omission
co = load("l5_co")
if co:
    rows = {"closed": [], "open": []}
    for rep in co["repeats"]:
        for k in ("closed", "open"):
            x = rep[k]
            q = [y for y in x["requests"] if y[2] is not None]
            e2e = [y[2] for y in q]
            a, b = x["stall_s"]
            rows[k].append({"n": len(q), "req_s": len(q) / x["duration_s"], "e2e_p50": pct(e2e, 50), "e2e_p99": pct(e2e, 99),
                            "e2e_p999": pct(e2e, 99.9), "e2e_max": max(e2e), "slow_1s": sum(1 for v in e2e if v > 1000),
                            "sent_during_stall": sum(1 for y in x["requests"] if y[0] is not None and a <= y[0] < b),
                            "stall": [a, b]})
    OUT["co"] = {k: {f: med([p[f] for p in v]) for f in v[0] if f != "stall"} for k, v in rows.items()}
    rep0 = co["repeats"][0]
    OUT["co_scatter"] = {k: [[round(y[0], 2), round(y[2])] for y in rep0[k]["requests"] if y[2] is not None] for k in ("closed", "open")}
    OUT["co_stall"] = rep0["closed"]["stall_s"], rep0["open"]["stall_s"]
    # wrk2-style correction of the closed loop: a request slower than the normal pace also stands for the requests its user
    # would have sent meanwhile, at the run's normal interval (median e2e), each with the latency still left
    corr = []
    for rep in co["repeats"]:
        q = [y[2] for y in rep["closed"]["requests"] if y[2] is not None]
        base = pct(q, 50)
        out = []
        for v in q:
            out.append(v)
            t = v - base                      # HdrHistogram's recordValueWithExpectedInterval
            while t >= base:
                out.append(t)
                t -= base
        corr.append({"p99": pct(out, 99), "slow_1s": sum(1 for v in out if v > 1000), "n": len(out)})
    OUT["co_corrected"] = {f: med([c[f] for c in corr]) for f in corr[0]}

# ------------------------------------------------------------------ 10: warm-up and cache state, and the puzzle (bench)
b = load("l5_bench")
if b:
    keep = ("completed", "duration", "request_throughput", "output_throughput", "median_ttft_ms", "p99_ttft_ms", "median_tpot_ms",
            "p99_tpot_ms", "median_itl_ms", "p99_itl_ms")
    OUT["bench"] = {k: {f: v.get(f) for f in keep} | {"hits": v["metrics"].get("prefix_cache_hits"),
                                                        "queries": v["metrics"].get("prefix_cache_queries")}
                    for k, v in b["runs"].items()}
    OUT["bench_first"] = {"cold": b["cold_first5"], "warm": b["warm_next5"]}
cold = load("l5_cold")
if cold:
    OUT["cold"] = cold["starts"]

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump(OUT, open(os.path.join(SRC, "out", "l5.json"), "w"), indent=1)

# ------------------------------------------------------------------ the page's data (only what figures draw)
SL = {"gaps": fig, "budget": [[x["budget"], r(x["gap_max"]["median"]), r(x["gap_p99"]["median"]), r(x["doc_ttft"]["median"]),
                                bool(x.get("off"))] for x in budget_rows],
      "open": [[x["rate"], r(x["ttft_p50"]["median"]), r(x["ttft_p99"]["median"]), r(x["tpot_p50"]["median"], 2),
                r(x["tpot_p99"]["median"], 2), r(x["served_req_s"]["median"], 2), r(x["good_req_s"]["median"], 2),
                r(x["L_gauges"]["median"]), r(x["lambda_W"]["median"]), r(x["good_conv_req_s"]["median"], 2)] for x in open_rows],
      "target": TARGET, "closed256": OUT.get("closed256_scatter"), "wave": OUT.get("wave_scatter"), "co": OUT.get("co_scatter"),
      "co_stall": OUT.get("co_stall"),
      "even": [[int(k), r(v["ttft_p50"]["median"]), r(v["ttft_p99"]["median"]), r(v["tpot_p50"]["median"], 2),
                r(v["tpot_p99"]["median"], 2)] for k, v in sorted(OUT.get("even", {}).items(), key=lambda kv: int(kv[0]))]}
with open(os.path.join(SRC, "parts", "22_js_sl_data.js"), "w") as f:
    f.write("// written by src/code/l5_numbers.py from the world's runs and src/runs/; do not edit by hand\n")
    f.write("window.SL=" + json.dumps(SL, separators=(",", ":")) + ";\n")
print("l5_numbers: budget rows", len(budget_rows), "open rates", len(open_rows), "co", bool(co), "bench", bool(b))
