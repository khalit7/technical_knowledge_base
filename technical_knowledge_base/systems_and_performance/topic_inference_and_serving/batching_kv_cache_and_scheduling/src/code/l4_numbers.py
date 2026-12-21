"""l4_numbers.py: every number lesson 4 shows, from the world's numbers.json and published.json and this lesson's runs
(../runs/l4_chat.json, l4_fit.json, l4_fit2.json, l4_evict.json, l4_evict2.json, l4_fp8.json, l4_toy.json) and
../out/prefix_hash.json. Writes ../out/l4.json (all values, for checks) and ../parts/22_js_l4_data.js (window.KV, the
figure data). Run by build.sh; CPU only. Exact decimals (decimal.Decimal, half-up) so a rebuild prints the same digits.
"""
import json, math, os, statistics
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.abspath(os.path.join(SRC, "..", "..", "src", "world"))
N = json.load(open(os.path.join(WORLD, "numbers.json")))
P = json.load(open(os.path.join(WORLD, "published.json")))


def run(name):
    p = os.path.join(SRC, "runs", f"l4_{name}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def nv(key):
    x = N[key]
    return x["value"] if isinstance(x, dict) and "value" in x else x


def pv(key):
    return P[key]["value"]


def rnd(v, d=0):
    q = Decimal(1).scaleb(-d)
    r = Decimal(repr(v)).quantize(q, rounding=ROUND_HALF_UP)
    return float(r) if d else int(r)


med = statistics.median
O = {}
BT = 64                                                        # vLLM 0.35 block size (DEFAULT_BLOCK_SIZE, vllm/config/cache.py)
KVB = nv("model.7B.kv_bytes_per_token")                        # 57,344 bytes
ROOM = nv("vllm.sweep.server.kv_tokens")                       # 236,544 tokens (cap 256, the desk's default)
BLOCKS = nv("vllm.sweep.server.kv_blocks")                     # 3,696
O["desk"] = {"kv_bytes": KVB, "kv_kib": KVB / 1024, "room": ROOM, "blocks": BLOCKS, "kv_gib": nv("vllm.sweep.server.kv_gib"),
             "weights_gib": nv("vllm.sweep.server.weights_gib"), "block_tokens": BT, "block_mib": BT * KVB / 2**20,
             "usable_blocks": BLOCKS - 1, "req768_world": nv("vllm.kv_requests_of_768"),
             "req768_blocks": math.ceil(767 / BT), "fit768_cap256": (BLOCKS - 1) // math.ceil(767 / BT)}
assert BLOCKS * BT == ROOM

# ---- 1 fragmentation: the chat workload's real lengths (one run, 64 users, greedy, stop at EOS or 4,096)
ch = run("chat")
pr = ch["run"]["per_request"]
PL = [x["prompt_len"] for x in pr]
AL = [x["out_len"] for x in pr]
TL = [p + a for p, a in zip(PL, AL)]
CAP = 4096
reserve = [p + CAP for p in PL]
blocks = [math.ceil((t - 1) / BT) for t in TL]                 # the last token's K/V is never written (lesson 1)
O["chat"] = {"n": len(pr), "prompt_mean": statistics.mean(PL), "prompt_median": med(PL), "prompt_max": max(PL),
             "answer_mean": statistics.mean(AL), "answer_median": med(AL), "answer_max": max(AL), "answer_min": min(AL),
             "answers_at_cap": sum(a >= CAP for a in AL), "total_mean": statistics.mean(TL), "cap": CAP,
             "contig_used": sum(TL) / sum(reserve), "contig_fit": ROOM / statistics.mean(reserve),
             "blocks_mean": statistics.mean(blocks), "paged_used": sum(t - 1 for t in TL) / (BT * sum(blocks)),
             "last_block_waste_mean": statistics.mean(BT * b - (t - 1) for b, t in zip(blocks, TL)),
             "paged_fit": (BLOCKS - 1) / statistics.mean(blocks), "kv_max": ch["run"]["gauges"]["kv_usage_max"],
             "users": 64, "out_tok_s": ch["run"]["summary"]["out_tok_s"]}
O["chat"]["contig_waste"] = 1 - O["chat"]["contig_used"]
O["chat"]["contig_fit_whole"] = int(ROOM // statistics.mean(reserve))          # whole requests: 56
for lim in (1024, 2048):                                                        # a lower limit, answers cut at it
    O["chat"][f"used_at_{lim}"] = sum(p + min(a, lim) for p, a in zip(PL, AL)) / sum(p + lim for p in PL)
    O["chat"][f"cut_at_{lim}"] = sum(a > lim for a in AL)
O["chat"]["paged_waste"] = 1 - O["chat"]["paged_used"]
# the figure: the first 12 requests, reserved against used
O["chat"]["sample"] = [{"p": PL[i], "a": AL[i]} for i in range(12)]

# ---- 3, 4 capacity and preemption: one wave of N requests of 64 + 704 tokens, cap 512 (3 repeats)
fit = run("fit")
fit2 = run("fit2")
lv = {}
for src in (fit, fit2):
    if not src:
        continue
    for n, v in src["levels"].items():
        R = v["repeats"]
        prr = [q for r in R for q in r["per_request"]] if isinstance(R[0]["per_request"], list) else \
              [dict(zip(("max_gap_ms", "e2e_ms"), x)) for r in R      # committed runs store per_request as columns
               for x in zip(r["per_request"]["max_gap_ms"], r["per_request"]["e2e_ms"])]
        stalled = [q for q in prr if q["max_gap_ms"] and q["max_gap_ms"] > 1000]
        lv[int(n)] = {"n": int(n), "preempt": med([r["metrics"].get("preemptions") or 0 for r in R]),
                      "tok_s": med([r["summary"]["out_tok_s"] for r in R]),
                      "tpot": med([r["summary"]["tpot_ms"]["median"] for r in R]),
                      "dur": med([r["summary"]["duration_s"] for r in R]),
                      "kv_max": max(r["gauges"].get("kv_usage_max") or 0 for r in R),
                      "stalled_per_run": len(stalled) / len(R),
                      "stall_median_ms": med([q["max_gap_ms"] for q in stalled]) if stalled else None,
                      "stall_max_ms": max([q["max_gap_ms"] for q in stalled]) if stalled else None,
                      "e2e_median": med([q["e2e_ms"] for q in prr])}
O["fit"] = {"levels": [lv[k] for k in sorted(lv)]}
fs = fit["server"]["from_log"]
FB = fs["kv_blocks"]
O["fit"].update({"blocks": FB, "room": fs["kv_tokens"], "usable": FB - 1, "per_req": math.ceil(767 / BT),
                 "fit_calc": (FB - 1) // math.ceil(767 / BT), "kv_gib": fs["kv_gib"], "backend": fs["attention_backend"]})
assert fs["kv_tokens"] == nv("vllm.cap512.server.kv_tokens")
for k, v in lv.items():                                         # preemptions = N - 291, the rule the page states
    if v["preempt"]:
        assert v["preempt"] == k - O["fit"]["fit_calc"], (k, v)
O["fit"]["first_preempt_n"] = min([k for k, v in lv.items() if v["preempt"]], default=None)
O["fit"]["last_clean_n"] = max([k for k, v in lv.items() if not v["preempt"]], default=None)
if fit2 and "gaps320" in fit2:
    g = fit2["gaps320"]
    O["gaps320"] = {"streams": g["streams"], "preempt": g["metrics"].get("preemptions")}
O["cap512"] = {"tok_s": nv("vllm.cap512.c512.out_tok_s"), "tpot": nv("vllm.cap512.c512.tpot_ms.median"),
               "gap_max": nv("vllm.cap512.c512.itl_ms.max"), "preempt": nv("vllm.cap512.preemptions"),
               "running_max": nv("vllm.cap512.running_max"), "ttft": nv("vllm.cap512.c512.ttft_ms.median"),
               "e2e": nv("vllm.cap512.c512.e2e_ms.median"), "room": nv("vllm.cap512.server.kv_tokens"),
               "blocks": nv("vllm.cap512.server.kv_blocks"), "c256_tok_s": nv("vllm.sweep.c256.out_tok_s"),
               "c512_cap256_tok_s": nv("vllm.sweep.c512.out_tok_s")}
O["cap512"]["loss"] = 1 - O["cap512"]["tok_s"] / O["cap512"]["c256_tok_s"]

# ---- 5 prefix caching (world run: shared prompt workload, 251 questions, 32 tokens out, 3 repeats)
pf = {}
for side in ("on", "off"):
    for c in (1, 16):
        k = f"vllm.prefix.{side}_c{c}."
        pf[f"{side}_c{c}"] = {"ttft": nv(k + "ttft_ms.median"), "req_s": nv(k + "req_s"), "tpot": nv(k + "tpot_ms.median"),
                             "hit": nv(k + "hit_rate") if side == "on" else 0}
O["prefix"] = pf
O["prefix"].update({"c1_speedup": nv("vllm.prefix.c1.ttft_speedup"), "c16_speedup": nv("vllm.prefix.c16.ttft_speedup"),
                    "c1_gain": nv("vllm.prefix.c1.req_s_gain"), "c16_gain": nv("vllm.prefix.c16.req_s_gain")})
ph = json.load(open(os.path.join(SRC, "out", "prefix_hash.json")))
O["hash"] = ph
O["hash"]["hit_c1_calc"] = 19 / 20 * ph["share_of_prompt_from_cache_mean"]
O["hash"]["hit_c16_calc"] = 127 / 128 * ph["share_of_prompt_from_cache_mean"]

# ---- 6 eviction
ev = run("evict")
g = ev["modes"]["gpu_only"]["repeats"]
O["evict"] = {"A": med([r["A"]["ttft_ms"] for r in g]), "B": med([r["B"]["ttft_ms"] for r in g]),
              "C": med([r["C"]["ttft_ms"] for r in g]), "B_hits": med([r["B"]["metrics"]["prefix_cache_hits"] for r in g]),
              "C_hits": med([r["C"]["metrics"]["prefix_cache_hits"] for r in g]),
              "filler_kv_max": max(r["filler"]["gauges"]["kv_usage_max"] for r in g), "repeats": len(g),
              "filler_n": 256, "filler_blocks": 256 * math.ceil(1023 / BT),
              "cpu_tier_error": "server did not start: this Python build lacks os.memfd_create (server log)"}
ev2 = run("evict2")
if ev2:
    O["evict2"] = [{"n": int(n), "blocks": int(n) * math.ceil(1023 / BT),
                    "C": med([r["C"]["ttft_ms"] for r in reps]),
                    "C_hits": med([r["C"]["metrics"]["prefix_cache_hits"] for r in reps]),
                    "kv_max": max(r["filler_kv_max"] or 0 for r in reps)} for n, reps in ev2["levels"].items()]

if ev2:
    A2 = [r["A"]["ttft_ms"] for reps in ev2["levels"].values() for r in reps]
    B2 = [r["B"]["ttft_ms"] for reps in ev2["levels"].values() for r in reps]
    O["evict2_A"], O["evict2_B"] = med(A2), med(B2)                            # the page quotes A and B from this run

# what the pause at 292 is made of (calculated): every request needs its 12th block at position 704, so 767 - 704 = 63
# positions are left to write; the victim waits while the other 291 write theirs at the wave's time per token, then
# writes its own alone at one user's time per token (lesson 3's sweep, 1 user)
L292 = next(v for v in O["fit"]["levels"] if v["n"] == 292)
LEFT = 767 - 11 * 64
O["pause292"] = {"left": LEFT, "wait_calc_s": LEFT * L292["tpot"] / 1000, "alone_calc_s": LEFT * nv("vllm.sweep.c1.tpot_ms.median") / 1000,
                 "stall_s": L292["stall_median_ms"] / 1000,
                 "longer_s": L292["dur"] - next(v for v in O["fit"]["levels"] if v["n"] == 291)["dur"],
                 "free_at_704": O["fit"]["usable"] - 292 * 11}
# the preempted request against the last of the others, from the stored per-request columns (ms rounded)
_after = []
for _r in json.load(open(os.path.join(SRC, "runs", "l4_fit2.json")))["levels"]["292"]["repeats"]:
    _c = _r["per_request"]
    _v = max(range(len(_c["max_gap_ms"])), key=lambda i: _c["max_gap_ms"][i])
    _after.append(_c["e2e_ms"][_v] - max(e for i, e in enumerate(_c["e2e_ms"]) if i != _v))
O["pause292"]["after_last_other_s"] = [a / 1000 for a in _after]
O["pause292"]["admit_steps"] = 292 * 64 / 2048                                   # prompt tokens over the budget
# step counts in the wave of 292 (calculated): the prompts take ceil(18,688 / 2,048) = 10 steps to admit; a request
# admitted at step a writes answer token k at step a + k - 1 and needs its 12th block for token 641 (position 704);
# the newest (a = 10) is preempted at step 650; the first others (a = 1) finish at step 704, the last (a = 10) would
# at 713; the preempted request, resumed at 705, writes its remaining 63 tokens and finishes at 767
_adm = -(-292 * 64 // 2048)
_pre, _first, _last, _fin = _adm + 640, 1 + 703, _adm + 703, 1 + 703 + 63
O["pause292"].update({"admit_steps_int": _adm, "pre_step": _pre, "first_done": _first, "wait_steps": _first - _pre,
                      "alone_steps": _fin - _last})
_g = json.load(open(os.path.join(SRC, "runs", "l4_fit2.json")))["gaps320"]["streams"]
_late = [b - a for st in _g if not st["preempted"] for a, b in zip(st["t_ms"][600:700], st["t_ms"][601:701])]
O["pause292"]["late_step_ms"] = statistics.median(_late)                         # untouched answers, positions 600 to 700
O["pause292"]["wait_calc2_s"] = O["pause292"]["wait_steps"] * O["pause292"]["late_step_ms"] / 1000
O["pause292"]["alone_calc2_s"] = O["pause292"]["alone_steps"] * nv("vllm.sweep.c1.tpot_ms.median") / 1000
O["roof280_calc_ms"] = next(v for v in O["fit"]["levels"] if v["n"] == 256)["tpot"] * 288 / 256   # 280 runs as 288 (CUDA graph sizes step by 16 above 256)
# start-up memory (runs/l4_startup.json)
_st = json.load(open(os.path.join(SRC, "runs", "l4_startup.json")))
_d = _st["servers"]["cap256_default"]; _e = _st["servers"]["cap512"]
_held = _st["device_gib"] - _st["free_on_startup_gib"]
O["mem"] = {"device": _st["device_gib"], "cap": _st["cap_gib"], "held_before": _held,
            "inuse": _st["device_gib"] - _d["free_after_warmup_gib"] - _held, "kept": _d["kept_activations_gib"],
            "kept512": _e["kept_activations_gib"], "nontorch_growth": _e["consumed_gib"] - _d["consumed_gib"],
            "free_after": _d["free_after_warmup_gib"], "cache": _d["cache_gib"]}
O["mem"]["calc_cache"] = O["mem"]["cap"] - O["mem"]["inuse"] - O["mem"]["kept"]
# as vLLM 0.35's measure_kv_cache_bytes (v1/worker/extensible_kv_cache.py) counts it: memory used since start-up, less
# what is already committed to the KV cache, then the budget less the activations kept, cut to whole blocks
_nk = lambda v: _st["free_on_startup_gib"] - v["free_after_warmup_gib"] - v["committed_gib"]
O["mem"]["non_kv"], O["mem"]["non_kv512"] = _nk(_d), _nk(_e)
O["mem"]["budget"] = O["mem"]["cap"] - O["mem"]["non_kv"] - O["mem"]["kept"]
O["mem"]["budget512"] = O["mem"]["cap"] - O["mem"]["non_kv512"] - O["mem"]["kept512"]
O["mem"]["committed"] = _d["committed_gib"]
# whole 3.5 MiB blocks against vLLM's mapping: each of the 28 layers in 2 MiB pieces, 16 blocks of 128 KiB
# (blocks_within() and physical_bytes_for() in extensible_kv_cache.py)
for _k, _b in (("", O["mem"]["budget"]), ("512", O["mem"]["budget512"])):
    O["mem"]["whole" + _k] = int(_b * 1024 / 3.5)
    O["mem"]["pieces" + _k] = int(_b * 1024 ** 3 // (28 * 2 * 1024 ** 2))
O["mem"]["gb14_in_gib"] = 14.14e9 / 2 ** 30
_g = [r["filler"]["gauges"] for r in json.load(open(os.path.join(SRC, "runs", "l4_evict.json")))["modes"]["gpu_only"]["repeats"]]
O["filler_gauges"] = {"running_median": sorted({g["running_median"] for g in _g}), "running_max": max(g["running_max"] for g in _g),
                      "waiting_max": max(g["waiting_max"] for g in _g)}
O["filler_gauges"]["kv_peak"] = max(g["kv_usage_max"] for g in _g)
O["filler_gauges"]["kv_peak_blocks"] = O["filler_gauges"]["kv_peak"] * O["desk"]["usable_blocks"]       # 2,112 = 132 x 16

# ---- Advanced-ish asides: fp8 KV (the backend differs: FlashInfer, vLLM's choice for fp8)
f8 = run("fp8")
fl = f8["server"]["from_log"]
fr = f8["runs"]
fit384 = fr["fit384"]["repeats"]
O["fp8"] = {"room": fl["kv_tokens"], "blocks": fl["kv_blocks"], "kv_gib": fl["kv_gib"], "backend": fl["attention_backend"],
            "room_ratio": fl["kv_tokens"] / O["fit"]["room"],
            "one_tpot": fr["one"]["combined"]["tpot_ms.median"]["median"],
            "one_ttft": fr["one"]["combined"]["ttft_ms.median"]["median"],
            "fit384_preempt": med([r["metrics"].get("preemptions") or 0 for r in fit384]),
            "fit384_tok_s": med([r["summary"]["out_tok_s"] for r in fit384]),
            "fit384_kv_max": max(r["gauges"].get("kv_usage_max") or 0 for r in fit384),
            "c512_tok_s": fr["c512"]["combined"]["out_tok_s"]["median"],
            "c512_tpot": fr["c512"]["combined"]["tpot_ms.median"]["median"],
            "c512_gap_max": fr["c512"]["combined"]["itl_ms.max"]["median"],
            "c512_preempt": med([r["metrics"].get("preemptions") or 0 for r in fr["c512"]["repeats"]])}

# ---- the toy server: paged against slots (plain PyTorch, Qwen2.5-0.5B)
toy = run("toy")
if toy:
    O["toy"] = toy
tc = run("toy_control")
if tc:
    O["toy_control"] = tc["control"]

# ---- published, for At scale and the fragmentation comparison
L70 = pv("llama31_70b_kv_cache_bytes_per_token_bf16_calc")
L70f = pv("llama31_70b_kv_cache_bytes_per_token_fp8_calc")
H8 = pv("hgx_h200_8gpu_memory_calc")
O["pub"] = {"l70_kv": L70, "l70_kv_fp8": L70f, "hgx_gb": H8, "h200_gb": pv("h200_sxm_memory"),
            "ds_hit": pv("ds_day6_kv_cache_hit_rate"), "ds_tokens": pv("ds_day6_daily_tokens"),
            "l70_fp8_weights_gb": pv("llama31_70b_fp8_bf16head_decode_bytes_calc"),   # what a decode step reads
            # held in memory: the step's weights plus the 1.05 B-parameter input table (looked up, never multiplied),
            # in fp8 (1 byte) or bf16 (2 bytes): 71.6 to 72.66 GB
            "l70_resident_fp8_table_gb": pv("llama31_70b_fp8_bf16head_decode_bytes_calc") + pv("llama31_70b_input_embedding_params_calc") / 1e9,
            "l70_resident_bf16_table_gb": pv("llama31_70b_fp8_bf16head_decode_bytes_calc") + 2 * pv("llama31_70b_input_embedding_params_calc") / 1e9}
# 8 x H200 with Llama 3.1 70B in fp8 weights: room = 1,128 GB - 70.6 GB weights (rough, no working memory) in fp8 KV
room_gb = H8 - O["pub"]["l70_resident_bf16_table_gb"]                 # the larger figure: the smaller room
O["pub"]["l70_room_tokens_fp8"] = room_gb * 1e9 / L70f
O["pub"]["l70_users_8k"] = O["pub"]["l70_room_tokens_fp8"] / 8192

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump(O, open(os.path.join(SRC, "out", "l4.json"), "w"), indent=1, default=float)
FIG = {"chat": {"sample": O["chat"]["sample"], "cap": CAP, "bt": BT},
       "fit": [{"n": v["n"], "p": v["preempt"], "tok": rnd(v["tok_s"]), "stall": rnd(v["stall_median_ms"] or 0)}
               for v in O["fit"]["levels"]],
       "gaps": O.get("gaps320"), "evict2": O.get("evict2"), "names": ph["names"],
       "evict": {"A": rnd(O.get("evict2_A", O["evict"]["A"]), 1), "B": rnd(O.get("evict2_B", O["evict"]["B"]), 1)}}
open(os.path.join(SRC, "parts", "22_js_l4_data.js"), "w").write(
    "/* written by src/code/l4_numbers.py from the course world and src/runs/: do not edit */\nwindow.KV=" +
    json.dumps(FIG, separators=(",", ":")) + ";\n")
print(json.dumps({k: O[k] for k in ("desk", "chat", "fp8", "evict")}, indent=1, default=float)[:4000])
