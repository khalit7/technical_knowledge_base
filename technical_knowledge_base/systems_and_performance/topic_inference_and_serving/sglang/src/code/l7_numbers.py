"""l7_numbers.py: every number lesson 7's Reading tab prints, from this page's runs (src/runs/), its traces (l7_traces.py)
and the course world's numbers.json. Writes out/l7.json ({"fill": {key: text as printed}}) and parts/22_js_l7_data.js
(window.L7, for the figures). build.sh replaces each @@key@@ in the Reading tab with fill[key]; an unknown key stops the build.
usage: python3 src/code/l7_numbers.py   (the trace token counts are cached in runs/l7_tracefacts.json: they need the
       tokenizer, so run once with the world's Python, which has it: ~/kb_data/inference/venv/bin/python code/l7_numbers.py)
"""
import json, os, statistics as st, sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
RUNS = os.path.join(SRC, "runs")
W = json.load(open(os.path.join(SRC, "..", "..", "src", "world", "numbers.json")))


def f(v, d=0):                                     # half-up, thousands separated, as the page prints
    q = Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{q:,.{d}f}"


def wv(k):
    return W[k]["value"]


def load(name):
    p = os.path.join(RUNS, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else None


fill, data = {}, {}

# ------------------------------------------------------------------ the world and the start-up logs (section 1)
fill["one_sg"] = f(wv("sglang.sweep.c1.tpot_ms.median"), 2)
fill["one_vl_fi"] = f(wv("vllm.backend.FLASHINFER_c1.tpot_ms.median"), 2)
fill["one_vl_fa2"] = f(wv("vllm.backend.FLASH_ATTN_c1.tpot_ms.median"), 2)
fill["one_diff_pct"] = f(abs(wv("vllm.backend.FLASHINFER_c1.tpot_ms.median") - wv("sglang.sweep.c1.tpot_ms.median"))
                         / wv("vllm.backend.FLASHINFER_c1.tpot_ms.median") * 100, 1)
fill["w_gb"] = f(wv("model.7B.multiplied_gb"), 1)
KV_TOKEN_BYTES = 28 * 4 * 128 * 2 * 2              # layers x KV heads x head size x (K, V) x 2 bytes = 57,344 (56 KiB)

TRADE = {k: load("l7_trade_" + k) for k in ("vllm_fa2", "vllm_fi", "sgl", "sgl_mix", "sgl_mix2048")}
SU = load("l7_startup")                            # code/l7_startup.py: the lines each server printed at start
if SU:
    sg, vl = SU["sgl"], SU["vllm_fa2"]
    fill["sg_kv"] = f(sg["kv_tokens"])
    fill["vl_kv"] = f(vl["kv_tokens"])
    fill["vl_kv_fi"] = f(SU["vllm_fi"]["kv_tokens"])
    fill["sg_mfs"] = f(sg["mem_fraction_static"], 3)
    fill["sg_reserve_gb"] = f((1 - sg["mem_fraction_static"]) * sg["gpu_mem_gib"], 1)
    fill["sg_card_gib"] = f(sg["gpu_mem_gib"], 1)
    fill["sg_free_gib"] = f(sg["gpu_mem_gib_at_start"], 2)
    fill["sg_slack_share"] = f(1 - sg["mem_fraction_static"], 3)
    _slack = round(sg["gpu_mem_gib_at_start"] * (1 - sg["mem_fraction_static"]), 1)
    fill["sg_slack_gib"] = f(_slack, 1)
    fill["sg_w_gib"] = f(sg["weights_gib"], 1)
    fill["w_all_gb"] = f(wv("model.7B.params_check") * 2 / 1e9, 1)       # every weight in bf16
    fill["w_all_gib"] = f(wv("model.7B.params_check") * 2 / 2 ** 30, 1)
    fill["sg_pool_calc"] = f(round(sg["gpu_mem_gib_at_start"], 2) - sg["weights_gib"] - _slack, 1)
    fill["sg_mfs_run"] = f((sg["weights_gib"] + sg["kv_tokens"] * KV_TOKEN_BYTES / 2 ** 30) / sg["gpu_mem_gib"], 3)
    fill["sg_kv_gib"] = f(sg["kv_tokens"] * KV_TOKEN_BYTES / 2 ** 30, 2)
    fill["vl_kv_gib"] = f(vl["kv_tokens"] * KV_TOKEN_BYTES / 2 ** 30, 2)
    card = sg["gpu_mem_gib"]
    data["rt"] = {"card_gib": card,
                  "sg": {"weights_gib": sg["weights_gib"], "kv_gib": sg["kv_tokens"] * KV_TOKEN_BYTES / 2 ** 30,
                         "kv_tokens": sg["kv_tokens"]},
                  "vl": {"weights_gib": vl["weights_gib"], "kv_gib": vl["kv_tokens"] * KV_TOKEN_BYTES / 2 ** 30,
                         "kv_tokens": vl["kv_tokens"]}}
    for k in ("sg", "vl"):
        m = data["rt"][k]
        m["rest_gib"] = card - m["weights_gib"] - m["kv_gib"]

# ------------------------------------------------------------------ the traces (sections 2, 3, 7)
TF = os.path.join(RUNS, "l7_tracefacts.json")
if not os.path.exists(TF):
    sys.path.insert(0, HERE)
    import l7_traces as TRC

    def lcp(a, b):
        n = 0
        for x, y in zip(a, b):
            if x != y:
                break
            n += 1
        return n
    cv = TRC.conversations()
    by = {r["tag"]: r["prompt_ids"] for r in cv}
    pred, seen = [], []
    for r in cv:
        p = r["prompt_ids"]
        m = min(max([lcp(p, q) for q in seen] or [0]), len(p) - 1)
        pred.append({"tag": r["tag"], "len": len(p), "match": m})
        seen.append(p)
    json.dump({"conv": pred, "lcp01": lcp(by["conv0-turn1"], by["conv1-turn1"]),
               "c0t1": len(by["conv0-turn1"]), "c1t1": len(by["conv1-turn1"]), "c0t2": len(by["conv0-turn2"]),
               "docs48": [len(r["prompt_ids"]) for r in TRC.documents(48, seed=3)]}, open(TF, "w"))
TFD = json.load(open(TF))
conv = TFD["conv"]
fill["t_c0t1"], fill["t_c1t1"], fill["t_c0t2"] = f(TFD["c0t1"]), f(TFD["c1t1"]), f(TFD["c0t2"])
fill["t_lcp01"] = f(TFD["lcp01"])
fill["t_c0t2_new"] = f(TFD["c0t2"] - TFD["c0t1"])
fill["t_n"] = f(len(conv))
fill["t_ptot"] = f(sum(x["len"] for x in conv))
fill["t_pmin"], fill["t_pmax"] = f(min(x["len"] for x in conv)), f(max(x["len"] for x in conv))
data["tree"] = {"c0t1": TFD["c0t1"], "c1t1": TFD["c1t1"], "lcp01": TFD["lcp01"], "c0t2": TFD["c0t2"],
                "c0t2_new": TFD["c0t2"] - TFD["c0t1"], "ans": 7}

# ------------------------------------------------------------------ tree against blocks (section 3)
PX = load("l7_prefix")
if PX:
    R = PX["runs"]

    def share(r):
        return r["cached_total"] / r["prompt_total"] * 100
    per = {k: {q["tag"]: q for q in v["requests"]} for k, v in R.items()}
    sg = per["sgl_roomy"]
    eq = sum(1 for x in conv if (sg[x["tag"]].get("cached") or 0) == x["match"])
    more = sum(1 for x in conv if (sg[x["tag"]].get("cached") or 0) > x["match"])
    fill["t_pred_match"], fill["t_pred_diff"] = f(eq), f(more)
    b64 = sum(x["match"] // 64 * 64 for x in conv)
    v64 = R["vllm_roomy"]["cached_total"]
    fill["conv_sg"], fill["conv_vl"], fill["conv_vl16"] = (f(share(R["sgl_roomy"]), 1), f(share(R["vllm_roomy"]), 1),
                                                            f(share(R["vllm_b16_roomy"]), 1))
    fill["conv_sg_tok"], fill["conv_vl_tok"], fill["conv_vl16_tok"] = (f(R["sgl_roomy"]["cached_total"]), f(v64),
                                                                      f(R["vllm_b16_roomy"]["cached_total"]))
    fill["conv_pred64"] = f(b64)
    fill["conv_gap_tok"] = f(R["sgl_roomy"]["cached_total"] - v64)
    fill["conv_gap_per"] = f((R["sgl_roomy"]["cached_total"] - v64) / len(conv), 0)
    t1 = [x for x in conv if x["tag"].endswith("turn1")]
    fill["conv_t1_sg"] = f(st.median(sg[x["tag"]]["cached"] for x in t1))
    fill["conv_t1_vl"] = f(st.median(per["vllm_roomy"][x["tag"]]["cached"] for x in t1))
    ex = next(x for x in conv if x["tag"] == "conv0-turn2")
    data["blocks"] = {"ptot": sum(x["len"] for x in conv), "ex": {"len": ex["len"], "match": ex["match"]},
                      "rows": [{"label": "SGLang (page 1)", "pct": share(R["sgl_roomy"]), "c": "var(--c2)"},
                               {"label": "vLLM, blocks of 16", "pct": share(R["vllm_b16_roomy"]), "c": "var(--c5)"},
                               {"label": "vLLM, blocks of 64", "pct": share(R["vllm_roomy"]), "c": "var(--c1)"}]}
    data["blocks"]["tight"] = {"vl": [x["cached"] for x in R["vllm_tight"]["requests"]],
                               "sg": [x["cached"] for x in R["sgl_tight"]["requests"]],
                               "len": [x["prompt_tokens"] for x in R["sgl_tight"]["requests"]]}
    fill["ex_len"], fill["ex_match"] = f(ex["len"]), f(ex["match"])
    fill["ex_b64"], fill["ex_b16"] = f(ex["match"] // 64 * 64), f(ex["match"] // 16 * 16)
    fill["ex_vl"] = f(per["vllm_roomy"]["conv0-turn2"]["cached"])
    fill["ex_vl16"] = f(per["vllm_b16_roomy"]["conv0-turn2"]["cached"])
    fill["ex_sg"] = f(sg["conv0-turn2"]["cached"])
    fill["tight_sg"], fill["tight_vl"] = f(share(R["sgl_tight"]), 1), f(share(R["vllm_tight"]), 1)
    fill["tight_n"] = f(len(R["sgl_tight"]["requests"]))
    fill["tight_ptot"] = f(R["sgl_tight"]["prompt_total"])
    vt, stt = R["vllm_tight"]["requests"], R["sgl_tight"]["requests"]
    fill["tight_vl_full"] = f(sum(1 for x in vt if x["cached"] >= 960))
    fill["tight_vl_part"] = f(sum(1 for x in vt if 64 <= x["cached"] < 960))
    fill["tight_vl_part_min"] = f(min(x["cached"] for x in vt if 64 <= x["cached"] < 960))
    fill["tight_vl_part_max"] = f(max(x["cached"] for x in vt if 64 <= x["cached"] < 960))
    fill["tight_sg_full"] = f(sum(1 for x in stt if x["cached"] >= 1000))
    fill["tight_sg_part"] = f(sum(1 for x in stt if 64 <= x["cached"] < 1000))
    fill["tight_sg_small"] = f(st.median(x["cached"] for x in stt if x["cached"] < 64))
    fill["tight_sg_doc"] = f(st.median(x["cached"] for x in stt if x["cached"] >= 1000))
    fill["tight_sg_tok"], fill["tight_vl_tok"] = f(R["sgl_tight"]["cached_total"]), f(R["vllm_tight"]["cached_total"])
    fill["tight_errors"] = f(len(R["sgl_tight"]["errors"]) + len(R["vllm_tight"]["errors"]))

# ------------------------------------------------------------------ queue order (section 4)
OR = load("l7_order")
DOCPFX = 1017                                      # tokens a question shares with any other about its document (SGLang's full hits, section 3)
if OR:
    def oget(srv, burst):
        return OR["runs"][f"{srv}_{burst}"]
    LAB = {"sgl_fcfs": ("SGLang fcfs", "var(--c1)"), "sgl_lpm": ("SGLang lpm", "var(--c2)"),
           "sgl_dfs": ("SGLang dfs-weight", "var(--c3)"), "vllm": ("vLLM (arrival order)", "var(--c6)"),
           "sgl_fcfs_roomy": ("SGLang fcfs, roomy", "var(--mute)"), "sgl_lpm_roomy": ("SGLang lpm, roomy", "var(--mute)")}
    data["order"] = {}
    for burst, key in (("burst96", "b96"), ("burst192", "b192")):
        rows = []
        for srv in ("sgl_fcfs", "sgl_lpm", "sgl_dfs", "vllm") + (("sgl_fcfs_roomy", "sgl_lpm_roomy") if burst == "burst96" else ()):
            b = oget(srv, burst)
            rows.append({"label": LAB[srv][0], "c": LAB[srv][1], "hit": b["hit_share"]["median"] * 100,
                         "s": b["makespan_s"]["median"]})
            tag = key + "_" + srv.replace("sgl_", "")
            fill["ord_" + tag + "_hit"] = f(b["hit_share"]["median"] * 100, 1)
            fill["ord_" + tag + "_s"] = f(b["makespan_s"]["median"], 1)
        data["order"][key] = rows
    for burst, key in (("burst96", "b96"), ("burst192", "b192")):   # the most any order could reuse: each document computed once
        r0 = OR["runs"]["sgl_lpm_" + burst]["repeats"][0]
        docs = {}
        for tag, pt, ca, done in r0["requests"]:
            docs.setdefault(tag.split("-")[0], []).append(pt)
        ideal = sum(min(DOCPFX, p - 1) for v in docs.values() for p in v[1:])
        fill["ord_ceil" + key[1:]] = f(ideal / sum(p for v in docs.values() for p in v) * 100, 1)
    fill["ord_speed96"] = f(round(oget("sgl_fcfs", "burst96")["makespan_s"]["median"], 1) / round(oget("sgl_lpm", "burst96")["makespan_s"]["median"], 1), 1)  # from the printed values
    def _spread(key, ld):
        v = [r["hit_share"] * 100 for r in OR["runs"][key + "_" + ld]["repeats"]]
        return f"{min(v):.1f} to {max(v):.1f}"
    fill["ord_fcfs_spread96"] = _spread("sgl_fcfs", "burst96")
    fill["ord_fcfs_spread192"] = _spread("sgl_fcfs", "burst192")
    def _last(key):
        return f(st.median(max(x[3] for x in r["requests"]) for r in OR["runs"][key + "_burst96"]["repeats"]) / 1000, 1)
    fill["ord_lpm_last96"], fill["ord_fcfs_last96"] = _last("sgl_lpm"), _last("sgl_fcfs")
    fill["ord_lpm96"], fill["ord_fcfs96"] = fill["ord_b96_lpm_hit"], fill["ord_b96_fcfs_hit"]
    fill["ord_roomy_fcfs"] = fill["ord_b96_fcfs_roomy_hit"]
    data["order_cap"] = {"b96": "96 questions about 8 documents sent at once, room for 6,000 tokens of cache (about five documents' prompts); medians of 3 shuffles. Grey: SGLang with its full cache.",
                         "b192": "192 questions at once: more than 128 wait, so SGLang's lpm runs in arrival order until 128 are left; dfs-weight sorts the whole queue; medians of 3 shuffles."}

# ------------------------------------------------------------------ the trade (sections 6 and the opening)
NAMES = [("vllm_fi", "vLLM, FlashInfer", "var(--c1)"), ("vllm_fa2", "vLLM, FlashAttention 2", "var(--c6)"),
         ("sgl", "SGLang, default", "var(--c2)"), ("sgl_mix", "SGLang, mixed", "var(--c5)"),
         ("sgl_mix2048", "SGLang, mixed, chunk 2,048", "var(--c3)")]
SHORT = {"vllm_fi": "fi", "vllm_fa2": "fa", "sgl": "sg", "sgl_mix": "mx", "sgl_mix2048": "m2"}


def cm(srv, ld, k):
    c = TRADE[srv]["loads"][ld]["combined"].get(k)
    return None if c is None else c["median"]


have = [n for n in NAMES if TRADE.get(n[0])]
if have:
    data["trade"] = {"pois": [], "c64": []}
    rows_p, rows_c = [], []
    for srv, lab, c in have:
        s = SHORT[srv]
        p = {k: cm(srv, "poisson", k) for k in ("ttft_ms.median", "ttft_ms.p99", "itl_ms.p99", "gap.longest_gap_ms", "e2e_ms.median")}
        q = {k: cm(srv, "c64", k) for k in ("out_tok_s", "ttft_ms.median", "gap.gaps_over_100_per_stream", "itl_ms.p99",
                                            "gap.longest_gap_ms")}
        fill[f"pois_{s}_ttft"], fill[f"pois_{s}_ttft99"] = f(p["ttft_ms.median"], 1), f(p["ttft_ms.p99"])
        fill[f"pois_{s}_gap"], fill[f"pois_{s}_long"] = f(p["itl_ms.p99"], 1), f(p["gap.longest_gap_ms"])
        fill[f"c64_{s}_tok"], fill[f"c64_{s}_ttft"] = f(q["out_tok_s"]), f(q["ttft_ms.median"])
        fill[f"c64_{s}_n100"], fill[f"c64_{s}_gap"] = f(q["gap.gaps_over_100_per_stream"], 1), f(q["itl_ms.p99"], 1)
        fill[f"c64_{s}_long"] = f(q["gap.longest_gap_ms"])
        rows_p.append(f"<tr><td>{lab}</td><td class=\"n\">{fill[f'pois_{s}_ttft']}</td><td class=\"n\">{fill[f'pois_{s}_ttft99']}</td>"
                      f"<td class=\"n\">{fill[f'pois_{s}_gap']}</td><td class=\"n\">{fill[f'pois_{s}_long']}</td></tr>")
        rows_c.append(f"<tr><td>{lab}</td><td class=\"n\">{fill[f'c64_{s}_tok']}</td><td class=\"n\">{fill[f'c64_{s}_ttft']}</td>"
                      f"<td class=\"n\">{fill[f'c64_{s}_n100']}</td><td class=\"n\">{fill[f'c64_{s}_gap']}</td>"
                      f"<td class=\"n\">{fill[f'c64_{s}_long']}</td></tr>")
        data["trade"]["pois"].append({"label": lab, "c": c, "ttft": p["ttft_ms.median"], "gap99": p["itl_ms.p99"],
                                      "longest": p["gap.longest_gap_ms"]})
        data["trade"]["c64"].append({"label": lab, "c": c, "ttft": q["ttft_ms.median"], "gap99": q["itl_ms.p99"],
                                     "longest": q["gap.longest_gap_ms"]})
        if srv in ("vllm_fi", "sgl"):
            c256 = TRADE[srv]["loads"]["c256"]["combined"]
            fill[f"c256_{s}_tok"], fill[f"c256_{s}_ttft"] = f(c256["out_tok_s"]["median"]), f(c256["ttft_ms.median"]["median"])
            fill[f"c256_{s}_run"] = f(c256["running_max"]["median"])
    fill["tr_rows_pois"], fill["tr_rows_c64"] = "\n".join(rows_p), "\n".join(rows_c)
    e2e = [cm(n[0], "poisson", "e2e_ms.median") / 1000 for n in have]
    fill["pois_e2e_min"], fill["pois_e2e_max"] = f(min(e2e), 2), f(max(e2e), 2)
    data["trade_cap"] = {"pois": "Random arrivals: SGLang's default (orange) gives the first token soonest and pauses the streams longest; with mixed steps its medians and p99 gap match vLLM's, its tails do not.",
                         "c64": "Closed loop of 64 users: requests come in waves. SGLang's default pauses each stream once, for about a second, right after its first token; its p99 gap does not show it."}
    if TRADE.get("sgl") and TRADE.get("vllm_fi"):
        fill["pois_ttft_gain"] = f(round(cm("vllm_fi", "poisson", "ttft_ms.median"), 1) - round(cm("sgl", "poisson", "ttft_ms.median"), 1), 1)  # printed values
        # the waves of the first repeat at 64 users
        def waves(srv):
            s = sorted(TRADE[srv]["loads"]["c64"]["repeats"][0]["streams"], key=lambda x: x["sent_ms"])
            return [s[i * 64:(i + 1) * 64] for i in range(4)]
        wf, ws = waves("vllm_fi"), waves("sgl")
        fill["c64_fi_spread"] = f(st.median((w[-1]["sent_ms"] - w[0]["sent_ms"]) / 1000 for w in wf[1:]), 1)
        fill["c64_sg_spread"] = f(st.median(w[-1]["sent_ms"] - w[0]["sent_ms"] for w in ws[1:]))
        allsg = [x for w in ws for x in w]
        fill["c64_sg_pause_r1"] = f(st.median(x["max_gap_ms"] for x in allsg))  # repeat 1 only
        fill["c64_sg_pause"] = f(st.median(r["gap_report"]["median_stream_longest_gap_ms"] for r in TRADE["sgl"]["loads"]["c64"]["repeats"]))
        _r0 = TRADE["sgl"]["loads"]["c64"]["repeats"][0]["streams"]
        fill["c64_sg_nopause_r1"] = f(sum(1 for x in _r0 if x["over100"] == 0))
        fill["c64_sg_pause_share"] = f(st.median(r["gap_report"]["share_streams_gap_over_100"] for r in TRADE["sgl"]["loads"]["c64"]["repeats"]) * 100)
        fill["c64_sg_n100_2"] = f(st.median(r["gap_report"]["gaps_over_100_per_stream"] for r in TRADE["sgl"]["loads"]["c64"]["repeats"]), 2)
        fill["c64_sg_pause_at1"] = f(sum(1 for x in allsg if x["max_gap_at"] == 1) / len(allsg) * 100)
        fill["c64_sg_batches"] = f(64 * 512 / 4096)
        # the opening's streams: three of each engine's kept streams at 64 users, first repeat, first 6 s
        # three streams of the third wave (steady state) from runs/l7_waves.json, times from each engine's first send
        WV = json.load(open(os.path.join(RUNS, "l7_waves.json")))["runs"]
        P = {"rows": [], "range": [0, 6000]}
        for srv, nm in (("vllm_fi", "vLLM"), ("sgl", "SGLang")):
            ks = WV[srv]["kept_streams"][:3]
            t0 = min(k["sent_ms"] for k in ks)
            for i, k in enumerate(ks):
                P["rows"].append({"label": f"{nm} {i + 1}", "t": [k["sent_ms"] - t0] + [c - t0 for c in k["chunks_ms"]]})
        data["puzzle"] = P
        fill["sum_trade"] = (f"in waves (64 users) SGLang's first token is later ({fill['c64_sg_ttft']} against {fill['c64_fi_ttft']} ms) and about 9 in 10 of its answers pause once ({fill['c64_sg_pause']} ms at the median); "
                             f"with random arrivals SGLang's default gives first tokens {fill['pois_ttft_gain']} ms sooner "
                             f"({fill['pois_sg_ttft']} against {fill['pois_fi_ttft']} ms) and longer gaps (longest "
                             f"{fill['pois_sg_long']} against {fill['pois_fi_long']} ms); with mixed steps its medians match vLLM's at random arrivals; its tails were worse, and in the closed loop mixed steps with the default 4,096 chunk gave "
                             f"{fill['c64_mx_ttft']} ms first tokens: only the 2,048 chunk matched vLLM.")

# ------------------------------------------------------------------ the summary (rows written here so every number is filled)
if PX and have and SU:
    rows = [
        ("Random arrivals; the promise is a quick first token", "SGLang, default (by a little)",
         f"a prompt run alone finishes sooner: {fill['pois_sg_ttft']} against {fill['pois_fi_ttft']} ms (median)", "5, 6"),
        ("Random arrivals; the promise is a stream without pauses", "vLLM, or SGLang with mixed steps",
         f"no step waits for a prompt: longest gap {fill['pois_fi_long']} and {fill['pois_mx_long']} against {fill['pois_sg_long']} ms", "5, 6"),
        ("Requests in waves (a closed loop of 64 users)", "vLLM for the first token; SGLang for the stream after one pause",
         f"first token {fill['c64_fi_ttft']} against {fill['c64_sg_ttft']} ms; vLLM about {fill['c64_fi_n100']} pauses of about {fill['c64_fi_long']} ms per answer, SGLang about 9 in 10 answers one pause (median {fill['c64_sg_pause']} ms, 0 to about 2 s)", "6"),
        ("Chat turns, cache with room to spare", "SGLang (by a little)",
         f"the token grain (page size 1) also reuses each prompt's last part-filled block: {fill['conv_sg']}% against {fill['conv_vl']}%", "2, 3"),
        ("Shared documents, scarce cache, arrival order", "vLLM",
         f"it evicts block by block, so document starts survive: {fill['tight_vl']}% against {fill['tight_sg']}%", "3"),
    ]
    if OR:
        rows.append(("A burst of questions about shared documents", "SGLang with lpm or dfs-weight",
                     f"each document computed about once: {fill['ord_lpm96']}% from the cache against {fill['ord_fcfs96']}% (fcfs) and {fill['ord_b96_vllm_hit']}% (vLLM), scarce cache", "4"))
    rows += [
        ("256 users on one card", "vLLM",
         f"more cache room ({fill['vl_kv_fi']} against {fill['sg_kv']} tokens, both on FlashInfer) keeps all 256 running: {fill['c256_fi_tok']} against {fill['c256_sg_tok']} tokens/s (one run each, from section 6's aside, The closed loop in full, and 256 users)", "1, 6"),
        ("Several replicas, long shared prefixes", "A cache-aware router (not measured here)",
         "a prefix is reused only on the replica that holds it; lesson 12 measures it", "7"),
    ]
    fill["sum_rows"] = "\n".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in rows)
    fill["sum_puzzle"] = (f"(1) Neither engine is faster: at 64 users both make about the same tokens a second ({fill['c64_fi_tok']} and {fill['c64_sg_tok']}). "
                          f"vLLM mixes each wave's prompts into its 2,048-token steps, so every answer pauses about {fill['c64_fi_n100']} times for about {fill['c64_fi_long']} ms; "
                          f"SGLang runs them alone in batches of 4,096 tokens while every stream waits, so first tokens come later ({fill['c64_sg_ttft']} against {fill['c64_fi_ttft']} ms) and about 9 in 10 answers pause once, for {fill['c64_sg_pause']} ms at the median (0 to about 2 s, by the answer's batch in its wave). "
                          f"SGLang set to mix with vLLM's 2,048-token budget gives vLLM's numbers ({fill['c64_m2_ttft']} ms, a p99 gap of {fill['c64_m2_gap']} ms): the step rule, not the engine. "
                          f"(2) The tree reuses to the token and the blocks to the last full block of 64: {fill['conv_gap_per']} tokens a request on this trace, and with a scarce cache the blocks' finer eviction wins instead.")

# ------------------------------------------------------------------ write
os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
# one wave from idle (runs/l7_batch.json, code/l7_batch.py): the closed loop's numbers counted by hand
BT = json.load(open(os.path.join(RUNS, "l7_batch.json")))["runs"]
def _bmed(srv, ld, key):
    return st.median(st.median(r[key]) for r in BT[srv][ld])
# a wave of 64 from idle runs as 9 prefill batches: the first-sent prompt alone, seven of 8, then the last 7
# (first tokens grouped when less than 60 ms apart; the same grouping as the review's batch_spacing_v2.py)
def _groups(t):
    t = sorted(t); g = [[t[0]]]
    for x in t[1:]:
        (g[-1].append(x) if x - g[-1][-1] < 60 else g.append([x]))
    return [st.median(x) for x in g], [len(x) for x in g]
_W = [_groups(r["ttft_ms"]) for r in BT["sgl"]["n64"]]
assert all(z == [1, 8, 8, 8, 8, 8, 8, 8, 7] for _, z in _W), [z for _, z in _W]
_first = st.median(m[0] for m, _ in _W)                                     # the prompt prefilled alone
_T = st.median(b - a for m, _ in _W for a, b in zip(m[1:8], m[2:9]))       # spacing of the batches of 8
_last = st.median(m[8] - m[7] for m, _ in _W)                               # the last batch, 7 prompts
_dec = st.median(r["summary"]["itl_ms"]["median"] for r in BT["sgl"]["n64"])  # one decode step of 64
fill["b_first"], fill["b_T"], fill["b_last"], fill["b_dec"] = f(_first), f(_T), f(_last), f(_dec)
fill["b_n8_alone"] = f(st.median(min(r["ttft_ms"]) for r in BT["sgl"]["n8"]))
fill["b_n8_rest"] = f(st.median(st.median(sorted(r["ttft_ms"])[1:]) for r in BT["sgl"]["n8"]))
_rT, _rl, _rf, _rd = round(_T), round(_last), round(_first), round(_dec)
_g1 = st.median(m[1] - m[0] for m, _ in _W)                              # the first batch-to-batch gap
fill["b_gap1"] = f(_g1); _rg = round(_g1)
fill["b_ttft5"] = f(_rf + _rg + 3 * _rT)                 # batch 5 holds the median prompt
fill["b_pause5"] = f(3 * _rT + _rl + _rd)                # batches 6, 7, 8, the last one, a decode step
fill["b_pause1"] = f(_rg + 6 * _rT + _rl + _rd)          # the first-sent prompt waits through all 8 later batches
fill["b_per_prompt"] = f(_rT / 8)                         # one 512-token prompt's share of a batch of 8
_TF = json.load(open(os.path.join(RUNS, "l7_tracefacts.json")))
_o192 = [x[1] for r in json.load(open(os.path.join(RUNS, "l7_order.json")))["runs"]["sgl_lpm_burst192"]["repeats"] for x in r["requests"]]
fill["o192_min"], fill["o192_max"] = f(min(_o192)), f(max(_o192))
fill["doc_len_min"], fill["doc_len_max"] = f(min(_TF["docs48"])), f(max(_TF["docs48"]))
GP = json.load(open(os.path.join(RUNS, "l7_gaps.json")))            # code/l7_gaps.py: repeat 0 traced
fill["gp_n"] = f(len(GP["gaps_over_50"]))
fill["gp_lo"] = f(min(g["gap_ms"] for g in GP["gaps_over_50"])); fill["gp_hi"] = f(max(g["gap_ms"] for g in GP["gaps_over_50"]))
assert {g["first_tokens_inside"] for g in GP["gaps_over_50"]} == {2}
fill["gp_long"] = f(GP["longest"]["gap_ms"], 1); fill["gp_long_n"] = f(len(GP["longest"]["first_tokens_near"]))
fill["gp_long_sp"] = f(st.median(GP["longest"]["spacing_ms"]))
fill["b_nopause"] = f(7 * 4)                             # the last batch's 7 prompts, in each of 4 waves
_L1 = [x for x in json.load(open(os.path.join(RUNS, "l7_trade_sgl.json")))["loads"]["c64"]["repeats"][0]["streams"] if x["ttft_ms"] < 100]
assert len(_L1) == 4
fill["l1_first_lo"], fill["l1_first_hi"] = f(min(x["ttft_ms"] for x in _L1)), f(max(x["ttft_ms"] for x in _L1))
fill["l1_pause_lo"], fill["l1_pause_hi"] = f(min(x["max_gap_ms"] for x in _L1)), f(max(x["max_gap_ms"] for x in _L1))
fill["b_sg64_ttft"] = f(_bmed("sgl", "n64", "ttft_ms"))
fill["b_sg64_pause"] = f(_bmed("sgl", "n64", "max_gap_ms"))
fill["b_vl64_ttft"] = f(_bmed("vllm_fi", "n64", "ttft_ms"))
fill["b_vl64_gap"] = f(_bmed("vllm_fi", "n64", "max_gap_ms"))
fill["b_vl64_n100"] = f(st.median(sum(r["over100"]) / len(r["over100"]) for r in BT["vllm_fi"]["n64"]), 1)
fill["pois_running"] = f(8 * (float(fill["pois_e2e_min"]) + float(fill["pois_e2e_max"])) / 2)
# lesson 6's step model (its page's data file, written by its l6_numbers.py): the cost of the decoders' tokens in a mixed step
_l6t = open(os.path.join(SRC, "..", "..", "vllm", "src", "parts", "22_js_l6_data.js")).read()
L6 = json.loads(_l6t[_l6t.index("window.L6=") + 10:].rstrip().rstrip(";"))
fill["l6_per_dec"] = f(L6["models"]["default"]["per_decode"], 3)
fill["l6_dec28"] = f(round(float(fill["pois_running"])) * round(L6["models"]["default"]["per_decode"], 3), 1)
fill["l6_zero"] = f(round(L6["kvm"]["default"]["zero"], -3))
fill["l6_pr512"] = f(L6["models"]["default"]["per_prompt512"], 1)
fill["l6_dec28p"] = f(round(float(fill["pois_running"])) / 512 * float(fill["b_per_prompt"]), 1)
fill["pois_kv_max"] = f(round(float(fill["pois_running"])) * 768)
SUx = json.load(open(os.path.join(RUNS, "l7_startup.json")))
fill["m2_kv"] = f(SUx["sgl_mix2048"]["kv_tokens"])
fill["m2_mfs"] = f(SUx["sgl_mix2048"]["mem_fraction_static"], 3)
json.dump({"fill": fill}, open(os.path.join(SRC, "out", "l7.json"), "w"), indent=1, sort_keys=True)
with open(os.path.join(SRC, "parts", "22_js_l7_data.js"), "w") as fh:
    fh.write("// ---- Lesson 7's figure data, written by src/code/l7_numbers.py from src/runs/ (do not edit by hand)\n")
    fh.write("window.L7=" + json.dumps(data, separators=(",", ":"), default=lambda x: round(x, 3)) + ";\n")
print("keys", len(fill))
