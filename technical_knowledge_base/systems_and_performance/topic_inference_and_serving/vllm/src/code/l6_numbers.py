"""l6_numbers.py: every number lesson 6's Reading tab prints, from this page's runs (src/runs/) and the course world's numbers.json.
Writes out/l6.json ({"fill": {key: text as printed}, "data": ...}) and parts/22_js_l6_data.js (window.L6 = data, for the figures).
build.sh replaces each @@key@@ in the Reading tab with fill[key]; an unknown key stops the build.
usage: python3 src/code/l6_numbers.py
"""
import json, os, statistics as st
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
RUNS = os.path.join(SRC, "runs")
W = json.load(open(os.path.join(SRC, "..", "..", "src", "world", "numbers.json")))
E = json.load(open(os.path.join(RUNS, "l6_engine.json")))["configs"]
P = json.load(open(os.path.join(RUNS, "l6_procs.json")))
FL = json.load(open(os.path.join(RUNS, "l6_first_logprobs.json")))["runs"][0]
for extra in ("wide",):                            # configurations run on their own (l6_vllm.py engine:<name>), one file each
    fp = os.path.join(RUNS, f"l6_engine_{extra}.json")
    if os.path.exists(fp):
        E[extra] = json.load(open(fp))["configs"][extra]
TR = None
if os.path.exists(os.path.join(RUNS, "l6_engine_triton.json")):
    TR = json.load(open(os.path.join(RUNS, "l6_engine_triton.json")))["configs"].get("triton")


def f(v, d=0):                                     # half-up, thousands separated, as the page prints
    q = Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{q:,.{d}f}"


def pct(a, b, d=0):                                # how much smaller (or larger) b is than a, in %
    return f(abs(b - a) / a * 100, d) + "%"


def comb(cfg, load, key):                          # median over the repeats (S.combine in the world harness)
    return cfg["loads"][load]["combined"][key]["median"]


def rep_med(cfg, load, getter):                    # median over the repeats of a per-repeat value
    return st.median(getter(r) for r in cfg["loads"][load]["repeats"])


def solve(A, y):                                   # least squares by the normal equations (4 unknowns)
    n = len(A[0])
    M = [[sum(r[i] * r[j] for r in A) for j in range(n)] + [sum(r[i] * v for r, v in zip(A, y))] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                k = M[r][c] / M[c][c]
                M[r] = [a - k * b for a, b in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def step_model(cfg):
    """Step GPU time = a + b x decode requests + c x prompt tokens + m x [the step carries a prompt], fitted on every step of the
    first repeat at 256 users and at 18/s with 200 or more decoding requests. Returns the fit and its median absolute error."""
    rows = []
    for ln in ("c256", "p18"):
        rows += [r for r in cfg["loads"][ln]["repeats"][0]["step_rows"] if r[4] is not None and r[2] >= 200]
    A = [[1.0, r[2], r[1], 1.0 if r[0] > 0 else 0.0] for r in rows]
    y = [r[4] for r in rows]
    a, b, c, m = solve(A, y)
    err = st.median(abs(a + b * r[2] + c * r[1] + m * (r[0] > 0) - r[4]) for r in rows)
    return {"a": a, "per_decode": b, "per_prompt512": c * 512, "mixed": m, "err": err, "n": len(rows)}


def window(cfg, load):
    """First repeat, from the first to the last step with 250 or more requests in it: share of steps with a prompt, prompts per such step."""
    R = cfg["loads"][load]["repeats"][0]["step_rows"]
    cap = [i for i, r in enumerate(R) if r[0] + r[2] >= 250]
    Wn = R[cap[0]:cap[-1] + 1]
    pr = [r[0] for r in Wn if r[0] > 0]
    tok = st.mean(r[1] for r in Wn if r[0] > 0)        # prompt tokens in a mixed step; a chunked prompt counts once in tokens
    return {"steps": len(Wn), "share": len(pr) / len(Wn), "ppp": st.mean(pr), "tok": tok, "worth": tok / 512}


fill, data = {}, {}
D = E["default"]
# ---- the puzzle (whole runs, medians of 3 repeats)
fill["c256_req"] = f(comb(D, "c256", "req_s"), 1)
fill["p18_req"] = f(comb(D, "p18", "req_s"), 1)
fill["c256_tok"] = f(comb(D, "c256", "out_tok_s"))
fill["c64_tok"] = f(comb(D, "c64", "out_tok_s"))
fill["c1_tpot"] = f(comb(D, "c1", "tpot_ms.median"), 2)
fill["c1_dec"] = f(rep_med(D, "c1", lambda r: r["steps"]["decode_only"]["median"]), 2)
fill["c1_pr"] = f(rep_med(D, "c1", lambda r: r["steps"]["with_prompt"]["median"]), 1)
fill["c256_dec"] = f(rep_med(D, "c256", lambda r: r["steps"]["at_cap_by_prompts"]["0"]["median"]), 1)
fill["c256_kv"] = f(rep_med(D, "c256", lambda r: r["gauges"]["kv_usage_median"]) * 100) + "%"
# ---- windows (first repeat)
wc, wp = window(D, "c256"), window(D, "p18")
fill["c256_share"] = f(wc["share"] * 100) + "%"; fill["p18_share"] = f(wp["share"] * 100) + "%"
fill["c256_ppp"] = f(wc["ppp"], 1); fill["p18_ppp"] = f(wp["ppp"], 1)
fill["c256_win"] = f(wc["steps"]); fill["p18_win"] = f(wp["steps"])
fill["c256_worth"] = f(wc["worth"], 2); fill["p18_worth"] = f(wp["worth"], 2); fill["c256_mixtok"] = f(wc["tok"]); fill["p18_mixtok"] = f(wp["tok"])
# ---- the step model and the throughput it predicts
models = {k: step_model(v) for k, v in E.items() if "loads" in v and "c256" in v["loads"] and "p18" in v["loads"]}
if TR and "loads" in TR:
    models["triton"] = step_model(TR)
data["models"] = models
md = models["default"]
fill["m_dec"] = f(md["per_decode"], 3); fill["m_dec256"] = f(md["a"] + md["per_decode"] * 256, 1); fill["m_a"] = f(md["a"], 1)
fill["m_pr"] = f(md["per_prompt512"], 1); fill["m_mix"] = f(md["mixed"], 1); fill["m_err"] = f(md["err"], 1)
fill["m_n"] = f(md["n"])


def per_req(m, k):                                  # GPU ms per request at a full batch with k prompts per mixed step
    return m["a"] + 256 * m["per_decode"] + m["per_prompt512"] + m["mixed"] / k     # one full decode step's worth + its prompt + its share of a mixed step's extra


for name, k in (("c", wc["worth"]), ("p", wp["worth"]), ("e", 1.0), ("4", 4.0)):
    fill[f"pred_{name}_ms"] = f(per_req(md, k), 1)
    fill[f"pred_{name}_req"] = f(1000 / per_req(md, k), 1)
fill["tr_save_ms"] = f((md["mixed"] - models["triton"]["mixed"]) / wc["worth"], 1) if "triton" in models else ""
fill["tr_gain_pred"] = (f((per_req(md, wc["worth"]) / (per_req(md, wc["worth"]) - (md["mixed"] - models["triton"]["mixed"]) / wc["worth"]) - 1) * 100, 1) + "%") if "triton" in models else ""
fill["tr_save_pct"] = (f((md["mixed"] - models["triton"]["mixed"]) / wc["worth"] / per_req(md, wc["worth"]) * 100) + "%") if "triton" in models else ""
fill["tr_req_gain"] = pct(comb(D, "c256", "req_s"), comb(TR, "c256", "req_s")) if TR else ""
fill["p18_worth_x"] = f(wp["worth"], 3); fill["m_mix_x"] = f(md["mixed"], 2)
fill["pred_4b_ms"] = f(per_req(md, 2.0), 1); fill["fours_left"] = f(2048 - 255)
fill["mix_share_c"] = f(md["mixed"] / wc["worth"], 1); fill["mix_share_p"] = f(md["mixed"] / wp["worth"], 1); fill["mix_share_4"] = f(md["mixed"] / 4, 2)
# ---- the mixed step's price against the decoding batch's cached tokens (review round 1; after the expert's kvdep.py)
KVT = W["vllm.sweep.server.kv_tokens"]["value"]
def kv_model(cfg):
    """Every step of the first repeat at 256 users and 18/s with 8 or more decoding requests; cached tokens = the step log's cache share x the room.
    Fit: step ms = a + b gen + c prompt tokens + k cached + m [prompt] + q [prompt] x cached. Then the extra of each mixed step over a decode-only
    fit (a, b, k on decode-only steps) less its prompt tokens' cost (c), by cached-token bins."""
    rows = [r for ln in ("c256", "p18") for r in cfg["loads"][ln]["repeats"][0]["step_rows"] if r[4] is not None and r[2] >= 8]
    kv = [r[5] / 100 * KVT for r in rows]
    A = [[1.0, r[2], r[1], k, 1.0 if r[0] else 0.0, k if r[0] else 0.0] for r, k in zip(rows, kv)]
    x = solve(A, [r[4] for r in rows])
    dec = [(r, k) for r, k in zip(rows, kv) if not r[0]]
    x0 = solve([[1.0, r[2], k] for r, k in dec], [r[4] for r, k in dec])
    ext = [(k, r[4] - (x0[0] + x0[1] * r[2] + x0[2] * k + x[2] * r[1])) for r, k in zip(rows, kv) if r[0]]
    bins = []
    for lo, hi in ((0, 40e3), (40e3, 80e3), (80e3, 120e3), (120e3, 160e3), (160e3, 1e9)):
        e = [v for k, v in ext if lo <= k < hi]
        bins.append({"lo": lo, "hi": hi, "n": len(e), "extra": st.median(e) if len(e) > 5 else None})
    mk = [k for r, k in zip(rows, kv) if r[0]]
    return {"kv_dec_100k": x[3] * 1e5, "kv_mix_100k": x[5] * 1e5, "mix0": x[4], "zero": -x[4] / x[5], "bins": bins, "n": len(rows),
            "mix_med8": st.median(mk), "kv_dec_only_100k": x0[2] * 1e5}
kvm = {"default": kv_model(D)}
if TR and "loads" in TR: kvm["triton"] = kv_model(TR)
data["kvm"] = kvm
fill["kv_dec_100k"] = f(kvm["default"]["kv_dec_100k"], 1); fill["kv_mix_100k"] = f(kvm["default"]["kv_mix_100k"], 1)
fill["kv_reads"] = f(kvm["default"]["kv_mix_100k"] / kvm["default"]["kv_dec_100k"], 1)
km = kvm["default"]
fill["kv_dec_only"] = f(km["kv_dec_only_100k"], 1); fill["kv_reads2"] = f(km["kv_mix_100k"] / km["kv_dec_only_100k"], 1)
fill["kv_mix0"] = f(km["mix0"], 1); fill["kv_zero"] = f(round(km["zero"], -3)); fill["kv_med8"] = f(round(km["mix_med8"], -3))
data["kvread"] = {"dec": fill["kv_dec_100k"], "mix": fill["kv_mix_100k"], "reads": fill["kv_reads"]}
# the worked mixed step (section 7): the first step of the random run with one whole 512-token prompt and 250 or more decodes
RP = D["loads"]["p18"]["repeats"][0]["step_rows"]
wi = next(i for i, r in enumerate(RP) if r[0] == 1 and r[1] == 512 and r[2] >= 250 and r[4])
wr = RP[wi]; wkv = wr[5] / 100 * KVT
fill["wk_idx"] = str(wi + 1); fill["wk_dec"] = str(wr[2]); fill["wk_ms"] = f(wr[4], 1); fill["wk_kvpct"] = f(wr[5], 1) + "%"; fill["wk_kv"] = f(round(wkv, -3))
fill["wk_dec_ms"] = f(wr[2] * float(fill["m_dec"]), 1); fill["wk_pr_ms"] = fill["m_pr"]
fill["wk_sum"] = f(float(fill["wk_dec_ms"]) + float(fill["m_pr"]), 1)
fill["wk_diff"] = f(float(fill["wk_ms"]) - float(fill["wk_sum"]), 1)
fill["wk_line"] = f(km["mix0"] + km["kv_mix_100k"] * wkv / 1e5, 1)
# prompts' worth on the step model's own mixed steps (200 or more decodes)
for ln in ("c256", "p18"):
    mx = [r for r in D["loads"][ln]["repeats"][0]["step_rows"] if r[4] is not None and r[2] >= 200 and r[0] > 0]
    fill[f"{ln}_worth_m"] = f(st.mean(r[1] for r in mx) / 512, 2)
    fill[f"{ln}_pred_m_req"] = f(1000 / per_req(md, st.mean(r[1] for r in mx) / 512), 1)
if "triton" in kvm: fill["kv_tr_100k"] = f(kvm["triton"]["kv_mix_100k"], 1)
for name, m in kvm.items():
    for i, b in enumerate(m["bins"]):
        fill[f"kvb_{name}_{i}"] = "n/a" if b["extra"] is None else f(b["extra"], 1)
        fill[f"kvb_{name}_{i}_n"] = f(b["n"])
# cached tokens of the steps the step model was fitted on, when they carried a prompt
mixkv = [r[5] / 100 * KVT for ln in ("c256", "p18") for r in D["loads"][ln]["repeats"][0]["step_rows"] if r[4] is not None and r[2] >= 200 and r[0]]
fill["mix_kv_tok"] = f(round(st.median(mixkv), -3)); fill["mix_kv_pct"] = f(st.median(mixkv) / KVT * 100) + "%"
fill["kv_at_mmix"] = f(round((md["mixed"] - km["mix0"]) / (km["kv_mix_100k"] / 1e5), -2))
fill["kv_line_at_med"] = f(km["mix0"] + km["kv_mix_100k"] * st.median(mixkv) / 1e5, 1)
# ---- the random run over its window with the batch full (first repeat), and whether each server kept up at 18 a second
def full_window(cfg, load):
    R = cfg["loads"][load]["repeats"][0]["step_rows"]
    cap = [i for i, r in enumerate(R) if r[0] + r[2] >= 250]
    if not cap: return None
    Wn = R[cap[0]:cap[-1] + 1]; t = sum(r[4] for r in Wn) / 1e3
    # requests finished in the window, rebuilt from the step log: prompts are read in arrival order, so a prompt's
    # last piece is the step where the running prompt-token count crosses a multiple of 512; its request then
    # decodes for 255 more steps (its first answer token comes from the prompt's own step) and finishes
    cum = 0; done = [0] * len(R)
    for i, r in enumerate(R):
        k = (cum + r[1]) // 512 - cum // 512; cum += r[1]
        if k and i + 255 < len(R): done[i + 255] += k
    fin = sum(done[cap[0]:cap[-1] + 1])
    return {"s": t, "steps": len(Wn), "all_steps": len(R), "prompts_s": sum(r[1] for r in Wn) / 512 / t, "answers_s": sum(r[3] for r in Wn) / 256 / t,
            "finished": fin, "finished_s": fin / t, "gen_all": sum(r[3] for r in R)}
fw = full_window(D, "p18")
data["p18full"] = fw
fill["p18_full_s"] = f(fw["s"], 1); fill["p18_full_steps"] = f(fw["steps"]); fill["p18_all_steps"] = f(fw["all_steps"])
fill["p18_dur_s"] = f(D["loads"]["p18"]["repeats"][0]["summary"]["duration_s"], 1)
fill["p18_full_mean"] = f((fw["prompts_s"] + fw["answers_s"]) / 2, 1); fill["p18_full_prompts"] = f(fw["prompts_s"], 1); fill["p18_full_answers"] = f(fw["answers_s"], 1)
fill["p18_full_fin"] = f(fw["finished_s"], 1); fill["p18_full_fin_n"] = f(fw["finished"]); fill["p18_gen_all"] = f(fw["gen_all"])
fill["p18_gen_req"] = f(fw["gen_all"] // 255); fill["p18_gen_rem"] = f(fw["gen_all"] % 255)
fill["pred_p_hi"] = f((1000 / per_req(md, wp["worth"]) / fw["finished_s"] - 1) * 100) + "%"
cw = full_window(D, "c256"); fill["c256_win_fin"] = f(cw["finished"]); fill["c256_win_steps"] = f(cw["steps"]); fill["c256_win_fin_per"] = f(cw["finished"] / cw["steps"], 2); fill["c256_win_fin_s"] = f(cw["finished_s"], 1); fill["c256_win_step_ms"] = f(cw["s"] * 1000 / cw["steps"], 1); fill["p18_win_step_ms"] = f(fw["s"] * 1000 / fw["steps"], 1); fill["c256_win_sec"] = f(cw["s"], 2); fill["c256_dur_s"] = f(D["loads"]["c256"]["repeats"][0]["summary"]["duration_s"], 2); fill["p18_prompt_step"] = f(fill_p := float(fill["p18_share"].rstrip("%")) / 100 * wp["worth"], 2); fill["c256_prompt_step"] = f(float(fill["c256_share"].rstrip("%")) / 100 * wc["worth"], 2)
for name, c in (("fa", D), ("tr", TR)):
    if not c: continue
    reps = c["loads"]["p18"]["repeats"]
    fill[f"p18_{name}_runmax"] = f(max(r["gauges"]["running_max"] for r in reps))
    fill[f"p18_{name}_ttft"] = f(st.median(r["summary"]["ttft_ms"]["median"] for r in reps))
    fill[f"p18_{name}_ttft99"] = f(st.median(r["summary"]["ttft_ms"]["p99"] for r in reps) / 1000, 2)
fill["w_c256_req"] = f(W["vllm.sweep.c256.req_s"]["value"], 1)
# ---- async scheduling
N = E.get("noasync")
if N and "loads" in N:
    fill["na_c1_tpot"] = f(comb(N, "c1", "tpot_ms.median"), 2)
    fill["na_c1_dec"] = f(rep_med(N, "c1", lambda r: r["steps"]["decode_only"]["median"]), 2)
    fill["async_c1_save"] = f(comb(N, "c1", "tpot_ms.median") - comb(D, "c1", "tpot_ms.median"), 2)
    fill["na_c1_pct"] = pct(comb(D, "c1", "tpot_ms.median"), comb(N, "c1", "tpot_ms.median"))
    for ln in ("c64", "c256"):
        fill[f"na_{ln}_tok"] = f(comb(N, ln, "out_tok_s"))
        fill[f"na_{ln}_pct"] = pct(comb(D, ln, "out_tok_s"), comb(N, ln, "out_tok_s"))
# ---- configurations side by side (CUDA graphs)
cfgs = {}
for name, c in list(E.items()) + ([("triton", TR)] if TR else []):
    if "loads" not in c or "p18" not in c["loads"]:
        cfgs[name] = {"error": c.get("error", "incomplete")[:300]}; continue
    sv = c["server"]["from_log"]
    cfgs[name] = {"c1_tpot": comb(c, "c1", "tpot_ms.median"),
                  "c1_dec": rep_med(c, "c1", lambda r: r["steps"]["decode_only"]["median"]),
                  "c256_tok": comb(c, "c256", "out_tok_s"), "c256_req": comb(c, "c256", "req_s"),
                  "p18_req": comb(c, "p18", "req_s"), "p18_tok": comb(c, "p18", "out_tok_s"),
                  "cap0": rep_med(c, "c256", lambda r: r["steps"]["at_cap_by_prompts"]["0"]["median"]),
                  "graph_gib": sv.get("graph_gib"), "graph_s": sv.get("graph_capture_s"), "kv_tokens": sv.get("kv_tokens"),
                  "ready_s": c["server"].get("ready_s")}
    if name in models:
        m = models[name]; cfgs[name].update({"mixed": m["mixed"], "pr512": m["per_prompt512"], "per_dec": m["per_decode"],
                                             "pred_c": 1000 / per_req(m, wc["worth"]), "pred_p": 1000 / per_req(m, wp["worth"]), "pred_e": 1000 / per_req(m, 1.0)})
data["configs"] = cfgs
for name, c in cfgs.items():
    if "error" in c: continue
    for k, d in (("c1_tpot", 2), ("c1_dec", 2), ("c256_tok", 0), ("c256_req", 1), ("p18_req", 1), ("cap0", 1), ("graph_gib", 2), ("graph_s", 0),
                 ("mixed", 1), ("pr512", 1), ("pred_c", 1), ("pred_p", 1), ("pred_e", 1)):
        if c.get(k) is not None:
            fill[f"g_{name}_{k}"] = f(c[k], d)
if "eager" in cfgs and "error" not in cfgs["eager"]:
    ce, cd = cfgs["eager"], cfgs["default"]
    fill["eager_c1_save"] = f(ce["c1_tpot"] - cd["c1_tpot"], 1)
    fill["eager_c1_pct"] = f((ce["c1_tpot"] - cd["c1_tpot"]) / ce["c1_tpot"] * 100) + "%"
    fill["eager_c256_save"] = f(ce["cap0"] - cd["cap0"], 1)
# the cause of the mixed step's fixed price: written from the wide (graphs for mixed steps up to 2,048 tokens) and triton runs
# ---- the first replies after a start (every start: the procs one and one per configuration)
starts = [P["first_replies"]] + [c["first_replies"] for c in list(E.values()) + ([TR] if TR else []) if c.get("first_replies")]
def first_of(rs, kind): return next(r for r in rs if r["kind"] == kind)
def second_of(rs, kind): return [r for r in rs if r["kind"] == kind][1]
extra = [first_of(rs, "ids_lp")["client_ttft_ms"] - first_of(rs, "ids_lp")["time_to_first_token_seconds_mean_ms"] for rs in starts]
fill["first_starts"] = str(len(starts))
fill["first_extra"] = f(st.median(extra))
fill["first_extra_lo"] = f(min(extra)); fill["first_extra_hi"] = f(max(extra))
fill["first_rest_lo"] = f(min(extra) - FL["convert_0"]); fill["first_rest_hi"] = f(max(extra) - FL["convert_0"])
r0 = P["first_replies"]
fill["first_lp_client"] = f(first_of(r0, "ids_lp")["client_ttft_ms"])
fill["first_lp_vllm"] = f(first_of(r0, "ids_lp")["time_to_first_token_seconds_mean_ms"], 1)
fill["second_lp_client"] = f(second_of(r0, "ids_lp")["client_ttft_ms"], 1)
fill["first_ids_client"] = f(first_of(r0, "ids")["client_ttft_ms"], 1)
fill["convert_0"] = f(FL["convert_0"]); fill["convert_1"] = f(FL["convert_1"], 3)
data["first"] = {"order": [[r["kind"], r["client_ttft_ms"], r["time_to_first_token_seconds_mean_ms"]] for r in r0]}
# ---- processes
def proc(tree, pred):
    return next(p for p in tree if pred(p))
def gpu_mib(run, pid):
    return int(next(g for g in run["gpu"] if g.split(",")[0].strip() == str(pid)).split(",")[2].split()[0])


def procs(run):                                    # name, role, threads, CPU memory (GiB), GPU memory (MiB or None); no pids, no paths
    out = []
    for q in run["tree"]:
        role = ("API server" if "serve" in q["cmd"] else "helper" if "resource_tracker" in q["cmd"] else
                "engine core" if q["name"] == "VLLM::EngineCore" else "worker")
        g = next((gpu_mib(run, q["pid"]) for g in run["gpu"] if g.split(",")[0].strip() == str(q["pid"])), None)
        out.append({"name": q["name"], "role": role, "threads": q["threads"], "gib": q["rss_mib"] / 1024, "gpu": g})
    return out


one, two = procs(P["one_gpu"]), procs(P["two_gpu_tp2"])
data["procs"] = {"one": one, "two": two, "kv_one": P["one_gpu"]["server"]["from_log"]["kv_tokens"],
                 "kv_two": P["two_gpu_tp2"]["server"]["from_log"]["kv_tokens"]}
api = next(q for q in one if q["role"] == "API server"); core = next(q for q in one if q["role"] == "engine core")
fill["p1_api_thr"] = str(api["threads"]); fill["p1_api_mem"] = f(api["gib"], 1)
fill["p1_core_thr"] = str(core["threads"]); fill["p1_core_mem"] = f(core["gib"], 1); fill["p1_core_gpu"] = f(core["gpu"])
fill["p2_worker_gpu"] = f(next(q for q in two if q["role"] == "worker")["gpu"])
fill["p2_kv"] = f(data["procs"]["kv_two"])
# ---- the world's numbers this page quotes
for k, key, d in (("w_fa_c256", "vllm.backend.FLASH_ATTN_c256.out_tok_s", 0), ("w_fi_c256", "vllm.backend.FLASHINFER_c256.out_tok_s", 0),
                  ("w_tr_c256", "vllm.backend.TRITON_ATTN_c256.out_tok_s", 0), ("w_fa_c1", "vllm.backend.FLASH_ATTN_c1.tpot_ms.median", 2),
                  ("w_fi_c1", "vllm.backend.FLASHINFER_c1.tpot_ms.median", 2), ("w_tr_c1", "vllm.backend.TRITON_ATTN_c1.tpot_ms.median", 2),
                  ("w_kv", "vllm.sweep.server.kv_tokens", 0), ("w_blocks", "vllm.sweep.server.kv_blocks", 0),
                  ("w_c256_tok", "vllm.sweep.c256.out_tok_s", 0), ("w_c1_tpot", "vllm.sweep.c1.tpot_ms.median", 2)):
    fill[k] = f(W[key]["value"], d)
fill["w_tr_gain"] = pct(W["vllm.backend.FLASH_ATTN_c256.out_tok_s"]["value"], W["vllm.backend.TRITON_ATTN_c256.out_tok_s"]["value"])
fill["w_tr_gain_1"] = f((W["vllm.backend.TRITON_ATTN_c256.out_tok_s"]["value"] / W["vllm.backend.FLASH_ATTN_c256.out_tok_s"]["value"] - 1) * 100, 1) + "%"
data["backends"] = {b: {"c256": W[f"vllm.backend.{b}_c256.out_tok_s"]["value"], "c1": W[f"vllm.backend.{b}_c1.tpot_ms.median"]["value"]}
                    for b in ("FLASH_ATTN", "FLASHINFER", "TRITON_ATTN")}
# ---- the worked step (section 2): the first step at 256 users with the batch full and prompts in it, first repeat
R = D["loads"]["c256"]["repeats"][0]["step_rows"]
i = next(i for i, r in enumerate(R) if r[0] > 0 and r[0] + r[2] >= 250 and r[1] + r[3] <= 2048)
r = R[i]
fill["ex_idx"] = str(i + 1); fill["ex_ctx_req"] = str(r[0]); fill["ex_ctx_tok"] = f(r[1]); fill["ex_gen_req"] = str(r[2])
fill["ex_total"] = f(r[1] + r[3]); fill["ex_ms"] = f(r[4], 1); fill["ex_kv"] = f(r[5], 1) + "%"
fill["ex_line"] = (f"Iteration(...): {r[0]} context requests, {r[1]} context tokens, {r[2]} generation requests, {r[3]} generation tokens, "
                   f"iteration elapsed time: {r[4]:.2f} ms, GPU KV cache usage: {r[5]:.1f}%")
data["ex"] = r
fill["ex_sum"] = str(r[0] + r[2]); fill["ex_rest"] = str(256 - r[0] - r[2])
Rn = R[i + 1]; assert Rn[0] + Rn[2] == 256  # the rest are all in the next step
# ---- the step strips (section 3), first repeat: random arrivals from the first step with 250 running; closed loop around the first newcomer
def strip(cfg, load):
    R = cfg["loads"][load]["repeats"][0]["step_rows"]
    a = next(i for i, r in enumerate(R) if r[0] + r[2] >= 250)          # the batch first full
    if load == "c256":                                                  # closed loop: the first newcomer's prompt, less 40 steps
        a = next(i for i in range(a + 5, len(R)) if R[i][0] > 0) - 40
    return [[r[0], r[1], r[2], r[4]] for r in R[a:a + 80]]
data["strip"] = {"c256": strip(D, "c256"), "p18": strip(D, "p18")}
data["ppp"] = {"c": wc["worth"], "p": wp["worth"]}      # prompts' worth per mixed step (tokens / 512)
data["c1"] = {"dec": float(fill["c1_dec"]), "tpot": float(fill["c1_tpot"])}
if N and "loads" in N:
    data["c1"]["na_tpot"] = float(fill["na_c1_tpot"])

out = {"fill": fill, "data": data}
os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump(out, open(os.path.join(SRC, "out", "l6.json"), "w"), indent=1)
open(os.path.join(SRC, "parts", "22_js_l6_data.js"), "w").write(
    "// Written by src/code/l6_numbers.py from src/runs/ and the world's numbers.json: do not edit by hand.\n"
    "window.L6=" + json.dumps(data, separators=(",", ":")) + ";\n")
print(json.dumps(fill, indent=0))
