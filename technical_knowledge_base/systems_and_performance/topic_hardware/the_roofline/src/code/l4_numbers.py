"""l4_numbers.py: every number lesson 4 (The roofline) shows, from the course world's numbers.json and published.json and this
page's own runs (src/runs/l4_*.json, written by src/bench/m_l4.py). Writes src/out/l4.json (each value with how it was made) and
parts/22_js_rf_data.js (window.RF, the figures' data). Run by src/build.sh; CPU only, stdlib only.
Rounding: printed values use Decimal half-up, so the page does not change between Python versions."""
import json
import os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..")
WORLD = os.path.join(SRC, "../../src/world")
N = json.load(open(os.path.join(WORLD, "numbers.json")))
PUB = json.load(open(os.path.join(WORLD, "published.json")))
R = {k: json.load(open(os.path.join(SRC, "runs", f"l4_{k}.json"))) for k in ("rows", "l2", "add", "fuse")}
OUT = {}


def rd(x, d=0):
    q = Decimal(1).scaleb(-d) if d > 0 else Decimal(1)
    v = Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP)
    return int(v) if d == 0 else float(v)


def put(k, v, how):
    OUT[k] = {"value": v, "how": how}
    return v


# ---------------------------------------------------------------- the two roofs (the world's canonical measurements)
mm = N["matmul"]["bf16"]["8192"] if "bf16" in N["matmul"] else None
PEAK = put("peak_tflops", 220.7, "numbers.json matmul: the 8192 bf16 matmul, 4.98 ms, 2,647 MHz, 602 W (world/runs/matmul.json)")
BW = put("bw_gbps", N["memory"]["dram_read_gbps"]["value"], "numbers.json memory.dram_read_gbps: x.sum() over 4 GiB")
put("bw_mhz", N["memory"]["dram_read_gbps"]["sm_mhz"], "")
put("bw_w", rd(N["memory"]["dram_read_gbps"]["power_w"]), "")
RIDGE = put("ridge", rd(PEAK * 1e12 / (BW * 1e9)), "peak / bandwidth")
put("ridge_datasheet", rd(209.5e12 / 1792e9), "datasheet 209.5 TFLOP/s / 1,792 GB/s")
cu = N["roofline"]["cuda_fp32"]
put("lanes_peak", cu["compute_roof_tflops"]["value"], "world roofline, fp32 Triton FMA kernel, best point")
put("lanes_bw", cu["memory_roof_gbps"]["value"], "world roofline, the same kernel at low intensity")
put("lanes_ridge", rd(cu["ridge_flop_per_byte"]["value"]), "world roofline")
tb = N["roofline"]["tensor_bf16"]
assert rd(tb["ridge_flop_per_byte"]["value"]) == RIDGE, "the world's canonical ridge differs from this page's"
alt = tb["alternative_matmul_low_intensity"]
put("world_tensor_ridge", rd(alt["ridge_flop_per_byte"]["value"]),
    "numbers.json roofline.tensor_bf16.alternative_matmul_low_intensity: 219.1 / 1,470 (not canonical)")
put("world_tensor_memroof", rd(alt["memory_roof_gbps"]["value"]), "")
put("ridge_rows_alt", rd(alt["ridge_flop_per_byte"]["value"] * 8192 / (8192 - 2 * alt["ridge_flop_per_byte"]["value"])),
    "rows of the 8192 layer at the alternative ridge: solve 8192 m / (8192 + 2 m) = 149")


def roof(ai):
    return min(PEAK, ai * BW / 1e3)


# ---------------------------------------------------------------- the rows sweep (this page's run)
K = 8192
rows = []
for p in R["rows"]["points"]:
    m = p["m_rows"]
    t = p["telemetry"]
    kern = [k["name"] for k in p["kernels"] if "Memset" not in k["name"] and "splitKreduce" not in k["name"]]
    tile = ""
    if kern:
        nm = kern[0]
        for tok in ("64x64", "128x64", "256x64", "128x128", "128x256", "256x128"):
            if "_" + tok + "_" in nm:
                tile = tok.replace("x", " x ")
                break
    rows.append({"rows": m, "ai": round(p["ai"], 2), "tflops": round(p["tflops_median"], 2), "us": round(p["us_median"], 1),
                 "gbps": rd(p["gbps_median"]), "mhz": rd(t["sm_mhz_median"]), "w": rd(t["power_w_median"]) if t["power_w_median"] else None,
                 "spread_pct": round(100 * p["s_per_call"]["spread"], 2), "tile": tile,
                 "splitk": any("splitKreduce" in k["name"] for k in p["kernels"]),
                 "roof": round(roof(p["ai"]), 2), "pct_roof": rd(100 * p["tflops_median"] / roof(p["ai"])),
                 "mem_floor_us": round(p["bytes"] / (BW * 1e9) * 1e6, 1), "math_floor_us": round(p["flops"] / (PEAK * 1e12) * 1e6, 1)})
by = {r["rows"]: r for r in rows}
put("rows", rows, "src/runs/l4_rows.json (m_l4.py rows): median of 5 repeats of about 0.5 s each")
put("mhz_range_rows", [min(r["mhz"] for r in rows), max(r["mhz"] for r in rows)], "")
# where the ridge sits in rows of this layer: 8192 m / (8192 + 2 m) = ridge
put("ridge_rows", rd(RIDGE * K / (K - 2 * RIDGE), 0), "solve m K N / (m K + K N + m N) = ridge with K = N = 8192")
put("first_rows_75", next(r["rows"] for r in rows if r["tflops"] >= 0.75 * PEAK), "first row count at 75% of the compute roof")
# 128 rows worked: floors
r128 = by[128]
put("r128_flops_g", round(2 * 128 * K * K / 1e9, 2), "2 x 128 x 8192 x 8192")
put("r128_bytes_mb", round(2 * (128 * K + K * K + 128 * K) / 1e6, 1), "2 x (128 x 8192 + 8192 x 8192 + 128 x 8192)")
put("r1_bytes_mb", round(2 * (K + K * K + K) / 1e6, 2), "")
put("r8192_bytes_mb", round(2 * 3 * K * K / 1e6, 1), "")
put("r8192_tflop", round(2 * K ** 3 / 1e12, 2), "")

# ---------------------------------------------------------------- L2-sized weights at 1 row
l2 = [{"n": p["weight_n"], "mib": p["weight_mib"], "us": round(p["us_median"], 2), "gbps": rd(p["gbps_median"]),
       "mhz": rd(p["telemetry"]["sm_mhz_median"]), "kernel": (p["kernels"] or [{"name": ""}])[0]["name"][:90]} for p in R["l2"]["points"]]
put("l2_rows1", l2, "src/runs/l4_l2.json")

# ---------------------------------------------------------------- the add sweep (overhead)
# 2^24 elements: the first run's graph point ran at 1,447 MHz under the power cap with a 25% spread (a bad measurement);
# both modes of that size come from the rerun of review round 1 (src/runs/l4_add24.json)
re24 = json.load(open(os.path.join(SRC, "runs", "l4_add24.json")))["points"]
pts_add = [p for p in R["add"]["points"] if p["elements"] != 2 ** 24] + [p for p in re24 if p["elements"] == 2 ** 24]
adds = {}
for p in pts_add:
    e = p["elements"]
    a = adds.setdefault(e, {"elements": e, "bytes": 6 * e})
    t = p["telemetry"]
    if p["mode"] == "eager":
        a.update(eager_us=round(p["us_median"], 2), eager_mhz=rd(t["sm_mhz_median"]), eager_gbps=rd(p["gbps_median"]))
    else:
        a.update(graph_us=round(p["us_per_add"], 2), graph_mhz=rd(t["sm_mhz_median"]), graph_gbps=rd(p["gbps_median"]))
adds = [adds[k] for k in sorted(adds)]
for a in adds:
    a["dram_floor_us"] = round(a["bytes"] / (BW * 1e9) * 1e6, 3)
    a["l2_floor_us"] = round(a["bytes"] / (N["memory"]["l2_plateau_gbps"]["value"] * 1e9) * 1e6, 3)
put("add_mhz", [min(min(a["eager_mhz"], a["graph_mhz"]) for a in adds), max(max(a["eager_mhz"], a["graph_mhz"]) for a in adds)], "SM clock medians over every addition point")
put("adds", adds, "src/runs/l4_add.json (m_l4.py add; 2^24 from l4_add24.json): eager calls back to back; 20 adds per CUDA-graph replay")
small = [a for a in adds if a["elements"] <= 2 ** 18]
put("add_eager_flat", [min(a["eager_us"] for a in small), max(a["eager_us"] for a in small)], "2^10 to 2^18 elements")
put("add_graph_flat", [min(a["graph_us"] for a in small), max(a["graph_us"] for a in small)], "2^10 to 2^18 elements")
big = adds[-1]
put("add_big", big, "2^28 elements")
put("launch_eager_us", N["launch"]["us_per_kernel_eager"]["value"], "numbers.json launch")
put("launch_graph_us", rd(N["launch"]["us_per_kernel_graph"]["value"], 2), "numbers.json launch")

# ---------------------------------------------------------------- fusion
fz = []
for c in R["fuse"]["cases"]:
    u, f, ug, fg = c["unfused"], c["fused"], c["unfused_graph"], c["fused_graph"]
    fz.append({"rows": c["rows"], "width": c["width"], "elements": c["elements"], "same": c["same_result"],
               "unfused_us": round(u["us_median"], 2), "fused_us": round(f["us_median"], 2),
               "unfused_graph_us": round(ug["us_per_call"], 2), "fused_graph_us": round(fg["us_per_call"], 2),
               "unfused_mb": round(u["bytes"] / 1e6, 1), "fused_mb": round(f["bytes"] / 1e6, 1),
               "unfused_gbps": rd(u["gbps_median"]), "fused_gbps": rd(f["gbps_median"]),
               "unfused_mhz": rd(u["telemetry"]["sm_mhz_median"]), "fused_mhz": rd(f["telemetry"]["sm_mhz_median"]),
               "unfused_kernels": len(u["kernels"]), "fused_kernels": len(f["kernels"]),
               "unfused_floor_us": round(u["bytes"] / (BW * 1e9) * 1e6, 1), "fused_floor_us": round(f["bytes"] / (BW * 1e9) * 1e6, 1),
               "ai_unfused": round(3 / 14, 2), "ai_fused": 0.5})
put("fuse", fz, "src/runs/l4_fuse.json (m_l4.py fuse)")

# ---------------------------------------------------------------- whole steps on the roofline (world runs, counted here)
q5, q7 = N["token_qwen0_5b"], N["token_qwen7b"]
# 0.5B: tied embeddings, so the output layer multiplies the whole table: 2 FLOPs per weight per token; attention over 129 positions
f05_tok = 2 * q5["params"] + 24 * 14 * 64 * 129 * 2 * 2
# 7B: untied: the input table (152,064 x 3,584) is only looked up (one row read), the output layer is a separate matmul
emb7 = 152064 * 3584
mm7 = q7["params"] - emb7                     # weights that are multiplied (layers + output layer)
f07_tok = 2 * mm7 + 28 * 28 * 128 * 129 * 2 * 2
put("emb7_gb", round(emb7 * 2 / 1e9, 2), "152,064 x 3,584 x 2 bytes (config: tie_word_embeddings false)")
w7_read = mm7 * 2
put("w7_read_gb", round(w7_read / 1e9, 2), "(params - input table) x 2 bytes")
kv5, kv7 = q5["kv_bytes_per_token"] * 160, q7["kv_bytes_per_token"] * 160
put("floor7_ms", round((w7_read + kv7) / (BW * 1e9) * 1e3, 2), "(weights read + KV cache of 160 positions) / 1,684 GB/s")
put("floor7_world_ms", q7["decode"]["1"]["floor_ms"]["value"], "numbers.json (since the world fix d39ae8e21: only the looked-up rows of the untied input table)")
assert abs(q7["decode"]["1"]["floor_ms"]["value"] - (w7_read + kv7) / (BW * 1e9) * 1e3) < 0.01, "the world's 7B floor differs from this page's count"
put("floor7_old_ms", round((q7["params"] * 2 + kv7) / (BW * 1e9) * 1e3, 2), "the floor counting the whole input table as read (the world before its fix, and lesson 0 before its correction)")
put("mm7_gbps", rd(w7_read / (q7["decode"]["1"]["by_category_ms"]["matmul"] / 1e3) / 1e9),
    "weights read / the graph step's matmul kernel time (9.04 ms)")
pts = []


def step(name, model, kind, batch, ms, flops, nbytes, mhz, src):
    ai = flops / nbytes
    tf = flops / (ms / 1e3) / 1e12
    d = {"name": name, "model": model, "kind": kind, "batch": batch, "ms": ms, "gflop": round(flops / 1e9, 2), "gb": round(nbytes / 1e9, 3),
         "ai": round(ai, 2), "tflops": round(tf, 3 if tf < 1 else 2), "roof": round(roof(ai), 2), "pct_roof": rd(100 * tf / roof(ai)),
         "floor_ms": round(max(flops / (PEAK * 1e12), nbytes / (BW * 1e9)) * 1e3, 3),
         "bound": "memory" if ai < RIDGE else "compute", "mhz": mhz, "src": src}
    pts.append(d)
    return d


d05 = q5["decode"]
for b in (1, 64):
    fl = b * f05_tok
    by_ = q5["weight_bytes"] + b * kv5
    g = d05[str(b)]["graph_ms"]
    step(f"0.5B decode, batch {b}, graph", "0.5B", "decode graph", b, g["value"], fl, by_, g["sm_mhz"], "world/runs/token_qwen0.5b.json")
    if b == 1:
        e = d05["1"]["eager_ms"]
        step("0.5B decode, batch 1, eager", "0.5B", "decode eager", 1, e["value"], fl, by_, e["sm_mhz"], "world/runs/token_qwen0.5b.json")
d7 = q7["decode"]
for b in (1, 64):
    fl = b * f07_tok
    by_ = w7_read + b * kv7
    g = d7[str(b)]["graph_ms"]
    step(f"7B decode, batch {b}, graph", "7B", "decode graph", b, g["value"], fl, by_, g["sm_mhz"], "world/runs/token_qwen7b.json")
# prefill of 1 and 64 prompts of 128 tokens, eager (world token_lib.Prefill, use_cache=False): body matmuls for every token,
# output layer for the last position, causal attention; bytes: the weights read once
T = 128
for model, q, L, H, dh, body, head, kvt in (("0.5B", q5, 24, 14, 64, q5["params"] - 151936 * 896, 151936 * 896, q5["kv_bytes_per_token"]),
                                            ("7B", q7, 28, 28, 128, q7["params"] - 2 * emb7, emb7, q7["kv_bytes_per_token"])):
    for b in (1, 64):
        att = L * H * dh * (T * (T + 1) // 2) * 2 * 2     # causal: each of T queries against its own and earlier positions
        fl = b * (2 * body * T + 2 * head + att)
        wbytes = q5["weight_bytes"] if model == "0.5B" else w7_read
        by_ = wbytes                    # the world's Prefill runs with use_cache=False: no KV cache written
        p = q["prefill"][str(b)]["ms"]
        step(f"{model} prefill, {b} prompt{'s' if b > 1 else ''} of 128 tokens", model, "prefill", b, p["value"], fl, by_, p["sm_mhz"],
             f"world/runs/token_qwen{'0.5b' if model == '0.5B' else '7b'}.json")
# activations of the eager 64-prompt prefill, a rough lower count: each layer's matmul inputs and outputs only (q, k, v, o,
# gate, up, the gate-times-up product, down), bf16, 8,192 tokens; norms, residual adds and attention internals left out
def act_bytes(h, i, kv, L, T=64 * 128):
    el = (h + h) + 2 * (h + kv) + (h + h) + 2 * (h + i) + 3 * i + (i + h)
    return el * 2 * T * L
act = {"7B": act_bytes(3584, 18944, 512, 28), "0.5B": act_bytes(896, 4864, 128, 24)}
for x in pts:
    if x["kind"] == "prefill" and x["batch"] == 64:
        m = x["model"]
        put(f"act64_{m}_gb", round(act[m] / 1e9), "matmul inputs and outputs of the eager 64-prompt prefill, estimated")
        put(f"ai64_act_{m}", 10 * rd(x["gflop"] * 1e9 / (x["gb"] * 1e9 + act[m]) / 10), "FLOPs / (weights + those activations)")
put("steps", pts, "FLOPs and minimum bytes counted here; times from the world's runs (graph and eager as named)")
put("f05_tok_g", round(f05_tok / 1e9, 3), "2 x 494,032,768 + attention 11.1 MFLOP")
put("f07_tok_g", round(f07_tok / 1e9, 2), "2 x (7,615,616,512 - 544,997,376) + attention")
# the KV cache does not share: intensity cap at long context, 7B on the bench, batch -> infinity: 2 N / (S x kv per token)
att7_per_pos = 28 * 28 * 128 * 2 * 2   # FLOPs per cached position per token: 28 layers x 28 query heads x 128 x (QK + PV) x 2
put("att7_ai", round(att7_per_pos / q7["kv_bytes_per_token"], 1), "attention alone: FLOPs per position / KV bytes per position (GQA: 7 query heads per KV head)")
for S in (160, 4096, 32768):
    cap = (2 * mm7 + att7_per_pos * S) / (S * q7["kv_bytes_per_token"])
    put(f"kvcap7_{S}", round(cap, 1), f"7B decode intensity limit at {S} positions as the batch grows: FLOPs per sequence (weights and attention over S positions) / its cache bytes")
# batch at which the 7B decode reaches the ridge at 160 positions: B f / (W + B kv) = ridge
B = RIDGE * w7_read / (f07_tok - RIDGE * kv7)
put("b_ridge7_160", rd(B), "solve B f / (W + B kv) = ridge, 160 positions")
put("b_ridge7_4096", None if f07_tok <= RIDGE * q7["kv_bytes_per_token"] * 4096 else rd(RIDGE * w7_read / (f07_tok - RIDGE * q7["kv_bytes_per_token"] * 4096)),
    "the same at 4,096 positions (None: never)")

# every decode batch of both guests against its floor (graph and eager), Advanced A8
dall = []
for model, q, ftok, wb, kv in (("0.5B", q5, f05_tok, q5["weight_bytes"], kv5), ("7B", q7, f07_tok, w7_read, kv7)):
    for b in sorted(q["decode"], key=int):
        d = q["decode"][b]; bi = int(b); fl = bi * ftok; nb = wb + bi * kv
        fl_ms = max(fl / (PEAK * 1e12), nb / (BW * 1e9)) * 1e3
        dall.append({"model": model, "batch": bi, "ai": round(fl / nb, 1), "floor_ms": round(fl_ms, 3),
                     "graph_ms": d["graph_ms"]["value"], "graph_mhz": d["graph_ms"]["sm_mhz"],
                     "eager_ms": d["eager_ms"]["value"], "pct_graph": rd(100 * fl_ms / d["graph_ms"]["value"]),
                     "kernels": d["graph_kernel_ms"].get("kernels")})
put("decode_all", dall, "numbers.json token runs; floors counted here (7B without its input table)")

# ---------------------------------------------------------------- overhead in the 0.5B step (lesson 0's counts)
put("k05", 1205, "numbers.json: kernels in one step")
put("k05_graph_floor_ms", round(1205 * N["launch"]["us_per_kernel_graph"]["value"] / 1e3, 2), "1,205 x 0.87 us")
put("k05_eager_floor_ms", round(1205 * N["launch"]["us_per_kernel_eager"]["value"] / 1e3, 2), "1,205 x 2.63 us")
# the combining rule applied to the graphed 0.5B step, with lesson 0's kernel-group split (lesson0/out/l0.json)
L0 = json.load(open(os.path.join(SRC, "..", "..", "src", "lesson0", "out", "l0.json")))
g0 = N["launch"]["us_per_kernel_graph"]["value"] / 1e3
fl05 = q5["decode"]["1"]["floor_ms"]["value"]
put("rule05_ms", round(fl05 + 1205 * g0, 2), "memory floor + 1,205 x 0.866 us")
over = {"layers": L0["acct_layer_ms"]["value"] - (L0["acct_layer_floor_ms"]["value"] + L0["acct_layer_n"]["value"] * g0),
        "attention": L0["acct_attn_ms"]["value"] - (L0["acct_attn_floor_us"]["value"] / 1e3 + 24 * g0),
        "small": L0["acct_tiny_ms"]["value"] - L0["acct_tiny_n"]["value"] * g0,
        "output": L0["acct_head_ms"]["value"] - (L0["acct_head_floor_ms"]["value"] + g0),
        "gaps": L0["acct_gaps_ms"]["value"]}
assert abs(fl05 + 1205 * g0 + sum(over.values()) - q5["decode"]["1"]["graph_ms"]["value"]) < 0.01, "graphed step does not close"
put("rule05_over", {k: round(v, 3) for k, v in over.items()}, "each group's measured time - (its memory floor + its kernels x 0.866 us)")
put("rule05_gap_ms", round(q5["decode"]["1"]["graph_ms"]["value"] - (fl05 + 1205 * g0), 2), "graphed step - rule")
put("cpu05_ms", round(1205 * L0["cpu_us_per_kernel"]["value"] / 1e3, 2), "1,205 x 4.66 us (lesson 0's issue time)")
put("k7", 1401, "numbers.json")
put("k7_eager_floor_ms", round(1401 * N["launch"]["us_per_kernel_eager"]["value"] / 1e3, 2), "1,401 x 2.63 us")

# ---------------------------------------------------------------- ridge points of other chips (published, dense)
P = PUB
chips = [
    ("RTX 5090 (the bench, measured)", PEAK, BW / 1e3, None, "this lesson: 220.7 TFLOP/s matmul, 1,684 GB/s read"),
    ("RTX 5090 (datasheet)", 209.5, 1.792, None, "RTX Blackwell whitepaper, Appendix A"),
    ("A100 SXM 80GB", 312, 2.039, None, "NVIDIA A100 data sheet"),
    ("H100 SXM", P["h100_sxm"]["bf16_dense_tflops"], P["h100_sxm"]["memory_bandwidth_tbps"], P["h100_sxm"]["fp8_dense_tflops"], "nvidia.com H100, read 2026-12-18"),
    ("B200", P["b200"]["bf16_dense_tflops"], P["b200"]["memory_bandwidth_tbps"], P["b200"]["fp8_dense_tflops"], "nvidia.com HGX and DGX B200 (per GPU = system / 8), read 2026-12-18"),
    ("Rubin (revised)", 4000, P["rubin"]["hbm_bandwidth_tbps"], 17500, "nvidia.com Vera Rubin NVL72, read 2026-12-18"),
    ("Rubin (as first announced)", 4000, P["rubin"]["hbm_bandwidth_tbps_original"], 17500, "NVIDIA developer blog, January 2026"),
    ("MI300X", P["mi300x"]["bf16_dense_tflops"], P["mi300x"]["memory_bandwidth_tbps"], P["mi300x"]["fp8_dense_tflops"], "AMD data sheet (via search excerpts, 2026-12-18)"),
    ("TPU v5p", P["tpu_v5p"]["bf16_tflops"], P["tpu_v5p"]["hbm_bandwidth_gbps"] / 1e3, None, "Google Cloud TPU v5p docs, read 2026-12-18"),
    ("Ironwood (TPU7x)", P["ironwood"]["bf16_tflops"], P["ironwood"]["hbm_bandwidth_gbps"] / 1e3, P["ironwood"]["fp8_tflops"], "Google Cloud TPU7x docs, read 2026-12-18"),
]
ridges = []
for name, tf, tb, f8, src in chips:
    ridges.append({"chip": name, "bf16_tflops": tf, "tbps": tb, "ridge_bf16": rd(tf / tb), "fp8_tflops": f8,
                   "ridge_fp8": rd(f8 / tb, 1) if f8 else None, "src": src})
put("ridges", ridges, "dense peak / memory bandwidth (calculated)")
put("b200_fp4_ridge", rd(P["b200"]["fp4_dense_tflops"] / P["b200"]["memory_bandwidth_tbps"]), "9,000 / 8")
# rows of an 8192 layer and of a 4096 layer needed to reach the H100's ridge (the 345 of the old page)
h = 989.5 / 3.35
put("h100_ridge_exact", round(h, 1), "")
put("h100_rows_4096", rd(h * 4096 / (4096 - 2 * h)), "solve 4096 m / (4096 + 2 m) = 295.4")

# ---------------------------------------------------------------- write
os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump(OUT, open(os.path.join(SRC, "out", "l4.json"), "w"), indent=1)
fig = {k: OUT[k]["value"] for k in ("peak_tflops", "bw_gbps", "ridge", "lanes_peak", "lanes_bw", "lanes_ridge", "rows", "adds", "fuse",
                                    "steps", "ridges", "l2_rows1", "decode_all")}
fig["l2_gbps"] = N["memory"]["l2_plateau_gbps"]["value"]
fig["lanes_pts"] = [[round(p["ai"], 3), round(p["tflops_median"], 2), p["k_fma"]] for p in
                    json.load(open(os.path.join(WORLD, "runs", "roofline.json")))["cuda"]["points"]]
with open(os.path.join(SRC, "parts", "22_js_rf_data.js"), "w") as f:
    f.write("// written by src/code/l4_numbers.py from the course world and src/runs/l4_*.json; do not edit by hand\n")
    f.write("window.RF=" + json.dumps(fig, separators=(",", ":")) + ";\n")
print("ridge", RIDGE, "ridge rows", OUT["ridge_rows"]["value"], "first 75%", OUT["first_rows_75"]["value"])
for s in pts:
    print(s["name"], s["ai"], s["tflops"], s["pct_roof"], s["floor_ms"], s["ms"])
print("floor7", OUT["floor7_ms"]["value"], "mm7 GB/s", OUT["mm7_gbps"]["value"], "kv caps", OUT["kvcap7_160"]["value"],
      OUT["kvcap7_4096"]["value"], OUT["kvcap7_32768"]["value"], "B ridge 7B", OUT["b_ridge7_160"]["value"], OUT["b_ridge7_4096"]["value"])
print("h100 rows 4096", OUT["h100_rows_4096"]["value"], [(r["chip"], r["ridge_bf16"], r["ridge_fp8"]) for r in ridges])
