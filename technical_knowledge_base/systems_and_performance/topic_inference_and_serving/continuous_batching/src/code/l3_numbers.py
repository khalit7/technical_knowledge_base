"""l3_numbers.py: every number lesson 3 shows, from the world's numbers.json and published.json and this lesson's runs
(../runs/l3_toy.json, l3_decode.json, l3_static.json). Writes ../out/l3.json (all values, for checks) and
../parts/22_js_cb_data.js (window.CB, the page's figure data). Run by build.sh; CPU only, no GPU.
Exact decimals for printed values (decimal.Decimal, half-up), so a rebuild prints the same digits on any Python.
"""
import json, os, statistics
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.abspath(os.path.join(SRC, "..", "..", "src", "world"))
N = json.load(open(os.path.join(WORLD, "numbers.json")))
P = json.load(open(os.path.join(WORLD, "published.json")))
TB = json.load(open(os.path.join(WORLD, "runs", "toy_bench.json")))
R = {k: json.load(open(os.path.join(SRC, "runs", f"l3_{k}.json"))) for k in ("toy", "decode", "static")}


def nv(key):
    x = N[key]                                                 # numbers.json keys are flat ("vllm.sweep.c1.out_tok_s")
    return x["value"] if isinstance(x, dict) and "value" in x else x


def rnd(v, d=0):
    q = Decimal(1).scaleb(-d)
    return float(Decimal(repr(v)).quantize(q, rounding=ROUND_HALF_UP)) if d else int(Decimal(repr(v)).quantize(q, rounding=ROUND_HALF_UP))


med = statistics.median
O = {}

# ---- the model and the bench (world)
BW, PEAK = 1684e9, 220.7e12                                   # bench: DRAM read, bf16 matmul (hardware world, canonical)
MULT_GB = nv("model.7B.multiplied_gb")                         # 14.141
MULT_P = 7_615_616_512 - 152_064 * 3_584                       # multiplied parameters: all minus the input table
OUT_P = 152_064 * 3_584                                        # the output layer (untied), multiplied
KVB = nv("model.7B.kv_bytes_per_token")                        # 57,344
F_DEC = 2 * MULT_P                                             # FLOPs per decoded token (2 per multiplied weight)
F_PRE = 2 * (MULT_P - OUT_P)                                   # per prompt token: no output layer except the last
O["model"] = {"mult_params": MULT_P, "mult_gb": MULT_GB, "floor_ms": nv("model.7B.floor_ms"), "kv_bytes": KVB,
              "gflop_decode": F_DEC / 1e9, "gflop_prefill": F_PRE / 1e9, "ridge": PEAK / BW}

# ---- the sweep (world, closed loop, 512 in, 256 out)
LEV = (1, 4, 16, 64, 256, 512)
sw = {}
for c in LEV:
    k = f"vllm.sweep.c{c}."
    sw[c] = {"tok_s": nv(k + "out_tok_s"), "req_s": nv(k + "req_s"), "ttft": nv(k + "ttft_ms.median"),
             "ttft_p99": nv(k + "ttft_ms.p99"), "tpot": nv(k + "tpot_ms.median"), "gap": nv(k + "itl_ms.median"),
             "gap_p99": nv(k + "itl_ms.p99")}
O["sweep"] = sw
flop_req = 512 * F_PRE + 256 * F_DEC
O["flop"] = {"per_request_tflop": flop_req / 1e12, "prefill_share": 512 * F_PRE / flop_req,
             "tflops_256": sw[256]["req_s"] * flop_req / 1e12, "frac_256": sw[256]["req_s"] * flop_req / PEAK,
             "world_tflops": nv("vllm.achieved_tflops_at_best"), "world_frac": nv("vllm.achieved_fraction_of_matmul"),
             "tflops_64": sw[64]["req_s"] * flop_req / 1e12, "tflops_1": sw[1]["req_s"] * flop_req / 1e12}
assert abs(O["flop"]["tflops_256"] - O["flop"]["world_tflops"]) < 0.06, O["flop"]
O["c1"] = {"floor_frac": nv("model.7B.floor_ms") / sw[1]["tpot"], "world_floor_frac": nv("vllm.floor_fraction_c1")}
O["cap512"] = {"tok_s": nv("vllm.cap512.c512.out_tok_s"), "tpot": nv("vllm.cap512.c512.tpot_ms.median"),
               "gap_max": nv("vllm.cap512.c512.itl_ms.max"), "preempt": nv("vllm.cap512.preemptions"),
               "running_max": nv("vllm.cap512.running_max"), "kv_tokens": nv("vllm.cap512.server.kv_tokens"),
               "ttft": nv("vllm.cap512.c512.ttft_ms.median")}
O["cap512"]["drop"] = 1 - O["cap512"]["tok_s"] / sw[256]["tok_s"]
O["cap512"]["fit_768"] = (O["cap512"]["kv_tokens"] // 64 - 1) // 12  # 64-token blocks, one held back by vLLM (lesson 4: 291 fit, the 292nd preempts)
O["kv"] = {"tokens": nv("vllm.sweep.server.kv_tokens"), "req768": nv("vllm.kv_requests_of_768"),
           "gib": nv("vllm.sweep.server.kv_gib")}

# ---- decode-only run (this lesson): step time against B
dec = {}
for b, lv in R["decode"]["levels"].items():
    b = int(b)
    gaps = [r["summary"]["itl_ms"]["median"] for r in lv["repeats"]]
    tps = [r["summary"]["out_tok_s"] for r in lv["repeats"]]
    ctx = 32 + 256                                             # mean context over the 512 decode steps
    mem = (MULT_GB * 1e9 + b * ctx * KVB) / BW * 1e3
    cmp_ = b * F_DEC / PEAK * 1e3
    dec[b] = {"step": med(gaps), "spread": (max(gaps) - min(gaps)) / med(gaps), "tok_s": med(tps),
              "mem_floor": mem, "cmp_floor": cmp_, "tflops": b * F_DEC / (med(gaps) / 1e3) / 1e12,
              "tpot": med(r["summary"]["tpot_ms"]["median"] for r in lv["repeats"])}
O["decode"] = dec
# where the floors cross (weights + KV at the mean context against B x FLOPs)
a = F_DEC / PEAK - 288 * KVB / BW
O["cross"] = {"B": (MULT_GB * 1e9 / BW) / a, "B_weights_only": (MULT_GB * 1e9 / BW) / (F_DEC / PEAK)}

# ---- static against continuous on the desk (this lesson)
st = R["static"]["repeats"]
O["desk_static"] = {"static_tok_s": med(r["static"]["useful_tok_s"] for r in st),
                    "cont_tok_s": med(r["continuous"]["useful_tok_s"] for r in st),
                    "waste": med(r["static"]["slot_waste"] for r in st),
                    "static_s": med(r["static"]["duration_s"] for r in st), "cont_s": med(r["continuous"]["duration_s"] for r in st)}
O["desk_static"]["gain"] = O["desk_static"]["cont_tok_s"] / O["desk_static"]["static_tok_s"]

# ---- the toy (this lesson's run with arrivals and a full queue; the world's toy_bench for step times by batch)
toy = {}
for scen, pols in R["toy"]["runs"].items():
    toy[scen] = {}
    for pol, reps in pols.items():
        g = lambda f: med(f(r) for r in reps)
        row = {"tok_s": g(lambda r: r["useful_tok_s"]), "ttft": g(lambda r: r["ttft_ms"]["median"]),
               "lat": g(lambda r: r["latency_ms"]["median"]), "steps": g(lambda r: r["decode_steps"]),
               "decode_s": g(lambda r: r["decode_s"]), "prefills": g(lambda r: r["prefills"]),
               "prefill_s": g(lambda r: r["prefill_s"]), "step_ms": g(lambda r: r["decode_step_ms_median"]),
               "rows": g(lambda r: r["decode_rows_mean"]), "wall": g(lambda r: r["duration_s"])}
        if "slot_waste" in reps[0]:
            row["batch_run_s"] = g(lambda r: (r["decode_s"] + r["prefill_s"]) / r["batches"])
            row["waste"] = g(lambda r: r["slot_waste"])
            row["pad"] = g(lambda r: r["prompt_pad_waste_mean"])
            row["batch"] = g(lambda r: r["batch_size_mean"])
        toy[scen][pol] = row
O["toy"] = toy
q = toy["queue"]
O["toy_queue"] = {"gain": q["continuous"]["tok_s"] / q["static"]["tok_s"], "steps_saved": 1 - q["continuous"]["steps"] / q["static"]["steps"]}
sb = TB["users"]["runs"]["64"]["iv"]["step_ms_by_batch"]
O["toy_steps"] = {"b1": sb["1"], "b64": sb["64"], "b63": sb["63"], "floor": nv("model.0.5B.floor_ms"),
                  "cmp64_ms": 64 * 2 * 494_032_768 / PEAK * 1e3, "single_256": nv("toy.step_ms.ii.token256")}

# ---- published (sources in the page's sources lines)
pub = lambda k: P[k]["value"]
O["pub"] = {"orca": pub("orca_headline"), "mlp_off": pub("mlperf_v50_llama2_70b_h200_nvidia_offline"),
            "mlp_srv": pub("mlperf_v50_llama2_70b_h200_nvidia_server"), "mlp_int": pub("mlperf_v50_llama2_70b_interactive_h200_nvidia"),
            "h200_bw": pub("h200_sxm_memory_bandwidth"), "h200_bf16": pub("h200_sxm_bf16_dense"), "h200_fp8": pub("h200_sxm_fp8_dense")}
O["pub"]["ridge_bf16"] = O["pub"]["h200_bf16"] / O["pub"]["h200_bw"]
O["pub"]["ridge_fp8"] = O["pub"]["h200_fp8"] / O["pub"]["h200_bw"]
O["pub"]["fp8_users"] = O["pub"]["ridge_fp8"] / 2                   # fp8: 1 byte and 2 FLOPs per weight per token
O["pub"]["int_share"] = O["pub"]["mlp_int"] / O["pub"]["mlp_srv"]

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)

# ---- section 5: one second of steps (round 2). Big steps carry a prompt piece and fill the 2,048-token budget beside the
# running decodes; cheap steps carry decodes only. Big-step cost: the 90th (256 users) or 99th (64 users) percentile gap.
SWR = json.load(open(os.path.join(WORLD, "runs", "vllm_sweep.json")))["levels"]
def rep_med(c, f):
    return med([f(r) for r in SWR[str(c)]["repeats"]])
O["second"] = {}
for c, big_key in ((256, "p90"), (64, "p99")):
    running = rep_med(c, lambda r: r["gauges"]["running_median"])
    prompt_s = nv(f"vllm.sweep.c{c}.req_s") * 512
    room = 2048 - running
    nbig = prompt_s / room
    big_ms = rep_med(c, lambda r: r["summary"]["itl_ms"][big_key])
    cheap_ms = nv(f"vllm.sweep.c{c}.itl_ms.median")
    ncheap = (1000 - nbig * big_ms) / cheap_ms
    O["second"][c] = {"running": running, "prompt_s": prompt_s, "room": room, "nbig": nbig, "big_ms": big_ms,
                      "big_total": nbig * big_ms, "cheap_ms": cheap_ms, "ncheap": ncheap, "per_tok": 1000 / (nbig + ncheap)}
# ---- Hugging Face generate() at 64 uniform requests (world runs/naive_hf.json): its decode step, estimated
HF = json.load(open(os.path.join(WORLD, "runs", "naive_hf.json")))["models"]["Qwen/Qwen2.5-7B-Instruct"]
_pf_rate = 512 * 13.05e9 / (HF["batch1"]["ttft_ms"]["median"] / 1e3)          # its 512-token prefill: FLOP/s reached
_pf_s = 64 * 512 * 13.05e9 / _pf_rate                                          # the 64 prompts read first
_step = (HF["uniform64"]["e2e_s"]["median"] - _pf_s) / 255 * 1e3
O["hf64"] = {"e2e_s": HF["uniform64"]["e2e_s"]["median"], "prefill_tflops": _pf_rate / 1e12, "prefill_s": _pf_s,
             "step_ms": _step, "vs_vllm": _step / O["decode"][64]["step"], "after_graphs": _step / O["decode"][64]["step"] / 1.24}
json.dump(O, open(os.path.join(SRC, "out", "l3.json"), "w"), indent=1, default=float)

# ---- figure data for the page (rounded to the printed precision)
CB = {"second": {k: {a: round(b, 2) for a, b in v.items()} for k, v in O["second"].items()}, "sweep": [[c, rnd(sw[c]["tok_s"]), rnd(sw[c]["tpot"], 2 if c == 1 else 1), rnd(sw[c]["ttft"]), rnd(sw[c]["gap"], 2 if c == 1 else 1),
                 rnd(sw[c]["req_s"] * flop_req / 1e12, 1)] for c in LEV],
      "prefill_share": rnd(O["flop"]["prefill_share"], 3), "peak": 220.7,
      "cap": {"run256": 256, "kv_full": rnd(O["cap512"]["fit_768"]), "running_max": rnd(O["cap512"]["running_max"]),
              "preempt": rnd(O["cap512"]["preempt"]), "tok_s_cap": rnd(sw[512]["tok_s"]), "tok_s_lift": rnd(O["cap512"]["tok_s"]),
              "ttft512": rnd(sw[512]["ttft"])},
      "decode": [[b, rnd(d["step"], 2), rnd(d["mem_floor"], 2), rnd(d["cmp_floor"], 2), rnd(d["tok_s"])] for b, d in sorted(dec.items())],
      "cross": rnd(O["cross"]["B"]), "floor": rnd(O["model"]["floor_ms"], 2)}
with open(os.path.join(SRC, "parts", "22_js_cb_data.js"), "w") as f:
    f.write("// written by src/code/l3_numbers.py from the world's numbers.json and this lesson's runs; do not edit by hand\n")
    f.write("window.CB=" + json.dumps(CB, separators=(",", ":")) + ";\n")
print(json.dumps({"cross": O["cross"], "flop": O["flop"], "desk_static": O["desk_static"], "toy_queue": O["toy_queue"]}, default=float))
