"""l0_numbers.py: every number lesson 0 (the Reading tab of this root page) quotes, from the world's numbers.json and run
files (../world/) and this folder's own run (out/issue.json, m_l0_issue.py), plus the calculations the lesson makes from them.

  python3 l0_numbers.py      (CPU only, no GPU; about a second)
Writes out/l0.json (the record, each value with where it came from) and ../parts/22_js_l0_data.js (window.L0D, the same
values for the figures). check_l0.py compares the built page's prose with out/l0.json.
"""
import json, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "..", "world")
N = json.load(open(os.path.join(W, "numbers.json")))
ISSUE = json.load(open(os.path.join(HERE, "out", "issue.json")))
NCCL = json.load(open(os.path.join(W, "runs", "nccl.json")))
PUB = N["published"]


def r(x, nd):
    q = Decimal(1).scaleb(-nd) if nd > 0 else Decimal(1)
    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))


T = N["token_qwen0_5b"]
D1 = T["decode"]["1"]
params, wbytes = T["params"], T["weight_bytes"]
layers, width, cache_len = T["layers"], T["width"], T["cache_len"]
vocab = 151936
heads, head_dim, kv_heads, inter = 14, 64, 2, 4864
emb_params = vocab * width
per_layer = (params - emb_params - width) // layers           # body weights per layer (final norm excluded)
attn_layer = width * width + width + 2 * (width * kv_heads * head_dim + kv_heads * head_dim) + width * width + width  # q, k, v (with biases), o, input norm
mlp_layer = 3 * width * inter + width                        # gate, up, down, post-attention norm
assert attn_layer + mlp_layer == per_layer, (attn_layer, mlp_layer, per_layer)
positions = T["prompt_tokens"] + 1                           # attention over the prompt and the new token
flops_weights = 2 * params
flops_attn = layers * heads * head_dim * positions * 2 * 2   # scores (q.k) and the weighted sum (p.v), 2 FLOPs per multiply-add
flops_token = flops_weights + flops_attn
bytes_step = D1["floor_ms"]["bytes"]
mm = N["matmul"]["bf16"]["8192"]
dram = N["memory"]["dram_read_gbps"]
tflops = mm["value"]
out = {}


def put(k, v, how, nd=None):
    out[k] = {"value": r(v, nd) if nd is not None else v, "how": how}


put("params", params, "numbers.json token_qwen0_5b.params")
put("weight_bytes", wbytes, "numbers.json")
put("weight_mb", wbytes / 1e6, "weight bytes / 1e6", 1)
put("layers", layers, "numbers.json"); put("width", width, "numbers.json")
put("emb_params", emb_params, "vocabulary 151,936 x width 896 (tied: the output layer reuses them)")
put("emb_mb", emb_params * 2 / 1e6, "x 2 bytes", 1)
put("per_layer_params", per_layer, "(params - embedding - final norm) / 24")
put("per_layer_mb", per_layer * 2 / 1e6, "x 2 bytes", 1)
put("attn_layer_mb", attn_layer * 2 / 1e6, "q, k, v, o projections and a norm, x 2 bytes", 1)
put("mlp_layer_mb", mlp_layer * 2 / 1e6, "gate, up, down and a norm, x 2 bytes", 1)
put("body_mb", per_layer * layers * 2 / 1e6, "24 layers", 1)
put("cache_bytes", bytes_step - wbytes, "KV cache of 160 positions x 12,288 bytes")
put("cache_mb", (bytes_step - wbytes) / 1e6, "", 2)
put("bytes_step", bytes_step, "weights + cache (numbers.json floor bytes)")
put("flops_weights", flops_weights, "2 FLOPs per weight per token")
put("flops_attn", flops_attn, "24 layers x 14 heads x 64 x 129 positions x 2 matmuls x 2")
put("flops_token", flops_token, "sum")
put("gflop_token", flops_token / 1e9, "", 3)
put("mflop_weights", flops_weights / 1e6, "", 0)
put("mflop_attn", flops_attn / 1e6, "", 1)
put("mm_tflops", tflops, "numbers.json matmul.bf16.8192"); put("mm_ms", mm["us"] / 1e3, "", 2)
put("mm_mhz", mm["sm_mhz"], ""); put("mm_w", mm["power_w"], "", 0)
put("mm_peak_at_clock", mm["peak_at_clock"], "209.5 x clock / 2,407"); put("mm_fraction", mm["fraction_of_peak_at_clock"] * 100, "", 0)
put("math_us", flops_token / (tflops * 1e12) * 1e6, "FLOPs / measured matmul rate", 1)
put("math_us_datasheet", flops_token / 209.5e12 * 1e6, "FLOPs / datasheet 209.5", 1)
put("dram_gbps", dram["value"], "numbers.json memory.dram_read_gbps"); put("dram_mhz", dram["sm_mhz"], ""); put("dram_w", dram["power_w"], "", 0)
put("floor_ms", D1["floor_ms"]["value"], "bytes / DRAM read", 2)
put("intensity", flops_token / bytes_step, "FLOPs / bytes", 2)
put("gpu_ratio", tflops * 1e12 / (dram["value"] * 1e9), "matmul rate / DRAM read rate", 0)
put("kernel_ms", ISSUE["kernels"]["sum_us"] / 1e3, "out/issue.json: the eager step's kernels summed (profiler), the same run as the issue and wall times", 2); put("kernels", D1["kernel_ms"]["kernels"], "")
put("graph_kernel_ms", D1["graph_kernel_ms"]["value"], "numbers.json: the same kernels summed inside one graph replay (profiler)", 2)
put("graph_gap_ms", D1["graph_ms"]["value"] - D1["graph_kernel_ms"]["value"], "graph step - its kernels", 3)
put("default_cpu_us_per_kernel", D1["eager_default_cache_ms"]["value"] * 1e3 / D1["eager_default_cache_ms"]["kernels"], "default-cache eager step / its kernels", 2)
put("b64_over_floor", T["decode"]["64"]["graph_ms"]["value"] / T["decode"]["64"]["floor_ms"]["value"], "batch-64 graph step / its floor", 1)
put("b64_graph_kernel_ms", T["decode"]["64"]["graph_kernel_ms"]["value"], "", 2); put("b64_kernels", T["decode"]["64"]["graph_kernel_ms"]["kernels"], "")
put("graph_ms", D1["graph_ms"]["value"], "", 2); put("graph_mhz", D1["graph_ms"]["sm_mhz"], ""); put("graph_w", D1["graph_ms"]["power_w"], "", 0)
put("eager_ms", D1["eager_ms"]["value"], "", 2); put("eager_mhz", D1["eager_ms"]["sm_mhz"], ""); put("eager_w", D1["eager_ms"]["power_w"], "", 0)
put("eager_spread_pct", D1["eager_ms"]["spread"] * 100, "", 1)
put("default_ms", D1["eager_default_cache_ms"]["value"], "", 2); put("default_kernels", D1["eager_default_cache_ms"]["kernels"], "")
put("default_kernel_ms", D1["eager_default_cache_ms"]["kernel_ms"], "", 2)
put("tps_graph", D1["tokens_per_s_graph"]["value"], "", 0); put("tps_eager", D1["tokens_per_s_eager"]["value"], "", 0)
put("eager_over_floor", D1["eager_ms"]["value"] / D1["floor_ms"]["value"], "", 1)
put("eager_over_math", D1["eager_ms"]["value"] / (flops_token / (tflops * 1e12) * 1e3), "", -1 if False else 0)
BC = ISSUE["kernels"]["by_category"]
for c, k in [("matmul", "mm"), ("elementwise and norms", "elem"), ("attention", "attn"), ("copy", "copy")]:
    put("cat_" + k + "_ms", BC[c]["sum_us"] / 1e3, "out/issue.json, eager step profile", 2); put("cat_" + k + "_n", BC[c]["n"], "")
put("tiny_n", BC["elementwise and norms"]["n"] + BC["copy"]["n"], "elementwise, norms and copies")
put("tiny_ms", (BC["elementwise and norms"]["sum_us"] + BC["copy"]["sum_us"]) / 1e3, "", 2)
# this lesson's own run
e, g, K = ISSUE["eager"], ISSUE["graph"], ISSUE["kernels"]
put("issue_eager_ms", e["issue_ms"]["median"], "out/issue.json: until the Python call returns", 2)
put("wall_eager_ms", e["wall_ms"]["median"], "out/issue.json: call + synchronize, empty queue at the start", 2)
put("issue_graph_ms", g["issue_ms"]["median"], "out/issue.json", 2)
put("issue_mhz", e["telemetry"]["sm_mhz_median"], ""); put("issue_w", e["telemetry"]["power_w_median"], "", 0)
put("cpu_us_per_kernel", e["issue_ms"]["median"] * 1e3 / K["n"], "issue time / kernels", 2)
put("gpu_us_per_kernel", K["sum_us"] / K["n"], "kernel time / kernels", 2)
put("gpu_busy_pct", K["sum_us"] / e["wall_ms"]["median"] / 10, "kernel time / eager step (same run)", 0)
put("tail_ms", e["wall_ms"]["median"] - e["issue_ms"]["median"], "wall - issue: the GPU finishing the queue after the call returns", 2)
put("kernel_median_us", K["median_us"], "", 2)
for b in K["bins"]:
    tag = f"{b['lo_us']}_{b['hi_us'] if b['hi_us'] is not None else 'up'}"
    put("bin_" + tag + "_n", b["n"], "out/issue.json"); put("bin_" + tag + "_ms", b["us"] / 1e3, "", 2)
L = N["launch"]
put("launch_us", L["us_per_kernel_eager"]["value"], "numbers.json launch", 2)
put("launch_graph_us", L["us_per_kernel_graph"]["value"], "", 2)
put("tiny_gpu_us", L["one_tiny_kernel_gpu_us"]["value"], "", 2)
put("launch_total_ms", L["us_per_kernel_eager"]["value"] * D1["eager_ms"]["value"] * 0 + L["us_per_kernel_eager"]["value"] * K["n"] / 1e3, "1,205 x 2.63 us", 2)
put("python_ms", e["issue_ms"]["median"] - L["us_per_kernel_eager"]["value"] * K["n"] / 1e3, "issue time - bare launches", 1)
put("graph_speedup", D1["eager_ms"]["value"] / D1["graph_ms"]["value"], "", 1)
# utilisation
head_bytes = emb_params * 2
put("head_mb", head_bytes / 1e6, "output layer, bf16", 1)
put("head_us", K["by_category"]["matmul"]["max_us"], "the longest kernel of the step (out/issue.json)", 0)
put("head_gbps", head_bytes / (K["by_category"]["matmul"]["max_us"] * 1e-6) / 1e9, "", 0)
put("head_pct", head_bytes / (K["by_category"]["matmul"]["max_us"] * 1e-6) / 1e9 / dram["value"] * 100, "", 0)
put("graph_gbps", bytes_step / (D1["graph_ms"]["value"] * 1e-3) / 1e9, "bytes / graphed step", 0)
put("graph_util_pct", D1["floor_ms"]["value"] / D1["graph_ms"]["value"] * 100, "floor / graphed step", 0)
put("vec_kb", width * 2 / 1e3, "one 896-number bf16 vector", 1)
T7 = N["token_qwen7b"]["decode"]["1"]
put("q7_floor_ms", T7["floor_ms"]["value"], "", 2); put("q7_graph_ms", T7["graph_ms"]["value"], "", 2)
put("q7_eager_ms", T7["eager_ms"]["value"], "", 2)
put("q7_util_pct", T7["floor_ms"]["value"] / T7["graph_ms"]["value"] * 100, "", 0)
put("q7_gb", N["token_qwen7b"]["weight_bytes"] / 1e9, "", 2)
Q7 = N["token_qwen7b"]
q7_mm_flops = Q7["matmul_weight_bytes"]["value"]  # 2 FLOPs per multiplied 2-byte weight = 1 FLOP per byte; the untied input table is only looked up
put("q7_gflop", q7_mm_flops / 1e9, "2 FLOPs per multiplied weight (matmul_weight_bytes / 2 bytes x 2); the untied input table is looked up, not multiplied; attention over 128 positions adds under 1%", 1)
put("q7_emb_gb", Q7["embedding_bytes"] / 1e9, "the untied input table, looked up one row per sequence", 2)
put("q7_mm_gbps", T7["matmul_weight_read_gbps"]["value"], "numbers.json: 7B matmul weights / matmul kernel time", 0)
put("q7_mm_pct", T7["matmul_weight_read_gbps"]["value"] / dram["value"] * 100, "over the DRAM read speed", 0)
put("q7_row_kb", Q7["width"] * 2 / 1e3, "one input-table row: width x 2 bytes", 0)
put("q7_h100_floor_ms", T7["floor_ms"]["bytes"] / (PUB["h100_sxm"]["memory_bandwidth_tbps"] * 1e12) * 1e3, "7B bytes per step / 3.35 TB/s", 1)
put("q7_math_ms", q7_mm_flops / (tflops * 1e12) * 1e3, "7B FLOPs / measured bf16 peak", 2)
put("q7_arith_pct", q7_mm_flops / (T7["graph_ms"]["value"] * 1e-3) / (tflops * 1e12) * 100, "FLOP/s achieved over the measured bf16 peak", 2)
put("q7_h100_arith_pct", q7_mm_flops / (T7["floor_ms"]["bytes"] / (PUB["h100_sxm"]["memory_bandwidth_tbps"] * 1e12)) / 989.5e12 * 100, "at the H100's weight-read floor, over its 989.5 dense bf16", 2)
put("kv_pos_bytes", (bytes_step - wbytes) / 160, "cache bytes / 160 positions", 0)
put("q7_mhz", T7["graph_ms"]["sm_mhz"], ""); put("q7_w", T7["graph_ms"]["power_w"], "", 0)
# batching
bt = {}
for b, v in T["decode"].items():
    bt[b] = {"floor": v["floor_ms"]["value"], "kernel": v["kernel_ms"]["value"], "graph": v["graph_ms"]["value"], "eager": v["eager_ms"]["value"], "tps": v["tokens_per_s_graph"]["value"]}
out["batch"] = {"value": bt, "how": "numbers.json token_qwen0_5b.decode"}
D64 = T["decode"]["64"]
put("b64_graph_ms", D64["graph_ms"]["value"], "", 2); put("b64_tps", D64["tokens_per_s_graph"]["value"], "", 0)
put("b64_floor_ms", D64["floor_ms"]["value"], "", 2)
put("b64_mhz", D64["graph_ms"]["sm_mhz"], ""); put("b64_w", D64["graph_ms"]["power_w"], "", 0)
put("b64_growth_pct", (D64["graph_ms"]["value"] / D1["graph_ms"]["value"] - 1) * 100, "", 0)
put("b64_tps_x", D64["tokens_per_s_graph"]["value"] / D1["tokens_per_s_graph"]["value"], "", 0)
put("b64_math_ms", 64 * flops_token / (tflops * 1e12) * 1e3, "64 x FLOPs / matmul rate", 2)
pf = T["prefill"]["64"]
put("pf64_ms", pf["ms"]["value"], "", 1); put("pf64_tflops", pf["matmul_tflops"]["value"], "", 0)
put("pf64_tps", pf["tokens_per_s"]["value"], "", 0); put("pf64_mhz", pf["ms"]["sm_mhz"], ""); put("pf64_w", pf["ms"]["power_w"], "", 0)
put("pf64_pct", pf["matmul_tflops"]["value"] / tflops * 100, "", 0)
# power
P = N["power"]
put("idle_w", P["idle_w"]["value"], "", 0); put("idle_mhz", P["idle_w"]["sm_mhz"], "")
put("sus_w", P["sustained_bf16_8192"]["power_w"], "", 0); put("sus_mhz", P["sustained_bf16_8192"]["sm_mhz"], ""); put("sus_tflops", P["sustained_bf16_8192"]["value"], "", 1)
z = P["data"][0]; rnd = P["data"][1]
put("zero_w", z["power_w"], "", 0); put("zero_mhz", z["sm_mhz"], ""); put("zero_tflops", z["value"], "", 0)
put("rand_w", rnd["power_w"], "", 0); put("rand_mhz", rnd["sm_mhz"], ""); put("rand_tflops", rnd["value"], "", 0)
J = P["joules_per_token"]
put("j1_mj", J[0]["value"], "", 0); put("j1_w", J[0]["power_w"], "", 0); put("j1_mhz", J[0]["sm_mhz"], ""); put("j1_tps", J[0]["tokens_per_s"], "", 0)
put("j64_mj", J[1]["value"], "", 1); put("j64_w", J[1]["power_w"], "", 0); put("j64_mhz", J[1]["sm_mhz"], ""); put("j64_tps", J[1]["tokens_per_s"], "", 0)
put("je_mj", J[2]["value"], "", 0); put("je_w", J[2]["power_w"], "", 0)
put("je_tps", J[2]["tokens_per_s"], "", 0)
put("j1_step_ms", 1e3 / J[0]["tokens_per_s"], "8 s of graph replays back to back, batch 1: 1 / tokens per second", 2)
put("j64_step_ms", 64e3 / J[1]["tokens_per_s"], "the same at batch 64: 64 / tokens per second", 2)
put("j_tps_x", J[1]["tokens_per_s"] / J[0]["tokens_per_s"], "batch 64 over batch 1 tokens per second, power runs", 0)
put("j_mj_x", J[0]["value"] / J[1]["value"], "batch 1 over batch 64 energy per token", 0)
put("clock_drop_pct", (1 - P["sustained_bf16_8192"]["sm_mhz"] / z["sm_mhz"]) * 100, "", 0)
# links
TR, NC = N["transfer"], N["nccl"]["all_reduce"]
put("h2d_gbps", TR["h2d_pinned_1gib_gbps"]["value"], "", 1); put("pcie_raw_gbps", TR["pcie5_x8_raw_gbps"]["value"], "", 1)
put("p2p_gbps", TR["gpu0_to_gpu1_1gib_gbps"]["value"], "", 1)
put("ar_floor_us", NC["latency_floor_us"]["value"], "", 1); put("ar_gbps", NC["busbw_plateau_gbps"]["value"], "", 1)
put("ar_1gib_ms", NC["at_1gib_us"]["value"] / 1e3, "", 1)
put("ar_grad_ms", wbytes / (NC["busbw_plateau_gbps"]["value"] * 1e9) * 1e3, "988 MB of bf16 gradients / bus bandwidth (2 ranks: bus = algorithm bandwidth)", 0)
put("dram_over_ar", dram["value"] / NC["busbw_plateau_gbps"]["value"], "", 0)
put("h100_over_ar", N["nccl"]["vs_published"]["h100_nvlink_over_bench_allreduce"]["value"], "", 0)
put("h100_grad_ms", wbytes / 450e9 * 1e3, "988 MB / 450 GB/s, ideal", 1)
put("h100_grad8_ms", 2 * 7 / 8 * wbytes / 450e9 * 1e3, "ring all-reduce over 8 GPUs: each sends 2 x 7/8 of 988 MB at 450 GB/s, ideal", 1)
pts = [[p["bytes"], p["us_median"]] for p in NCCL["all_reduce"]]
out["ar_points"] = {"value": pts, "how": "world/runs/nccl.json all_reduce (bytes, median us)"}
# CPU
C = N["cpu"]
put("cpu8_gflops", C["fp32_8_threads_best"]["value"], "", 0); put("gpu_fp32_tflops", N["matmul"]["fp32"]["8192"]["value"], "", 1)
put("cpu_vs_gpu_fp32", N["matmul"]["fp32"]["8192"]["value"] * 1e3 / C["fp32_8_threads_best"]["value"], "", 0)
put("cpu_math_ms", flops_token / (C["fp32_8_threads_best"]["value"] * 1e9) * 1e3, "FLOPs / 8-core fp32 rate", 2)
put("gpu_fp32_mhz", N["matmul"]["fp32"]["8192"]["sm_mhz"], "")
put("cpu_mhz", C["fp32_8_threads_best"]["core_mhz"], "")
# at scale (published)
h = PUB["h100_sxm"]
put("h100_floor_ms", bytes_step / (h["memory_bandwidth_tbps"] * 1e12) * 1e3, "bytes / 3.35 TB/s", 2)
put("h100_math_us", flops_token / (h["bf16_dense_tflops"] * 1e12) * 1e6, "FLOPs / 989.5 TFLOP/s", 2)
put("h100_ridge", h["bf16_dense_tflops"] * 1e12 / (h["memory_bandwidth_tbps"] * 1e12), "989.5 / 3.35", 0)
put("b200_70b_ms", 140e9 / (PUB["b200"]["memory_bandwidth_tbps"] * 1e12) * 1e3, "140 GB / 8 TB/s", 1)
put("l405_gb", 405e9 * 2 / 1e9, "405e9 x 2 bytes", 0)
put("l405_h100s", 405e9 * 2 / 80e9, "", 1)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
# section 6: one accounting of the graphed step against its floor, from the world's graph-replay profile (one run)
TR = json.load(open(os.path.join(W, "runs", "token_qwen0.5b.json")))
def graph_profile(b):
    return [d for d in TR["decode"] if d["batch"] == b][0]["profile_graph"]
PG = graph_profile(1); C = PG["by_category"]
bw = dram["value"] * 1e9
head_g_us = PG["top"][0]["us"]
assert "gemv" in PG["top"][0]["name"], "the longest graph kernel should be the output layer's matrix-times-vector"
layer_bytes = per_layer * layers * 2
put("acct_kernels_ms", PG["kernel_us"] / 1e3, "world runs/token_qwen0.5b.json decode batch 1 profile_graph", 3)
put("acct_head_ms", head_g_us / 1e3, "the output layer's one kernel in the graph replay", 3)
put("acct_head_floor_ms", head_bytes / bw * 1e3, "272.3 MB / 1,684 GB/s", 3)
put("acct_head_pct", head_bytes / bw / (head_g_us * 1e-6) * 100, "floor / measured", 0)
put("acct_layer_n", C["matmul"]["kernels"] - 1, "the 24 layers' matmul kernels")
put("acct_layer_mb", layer_bytes / 1e6, "the 24 layers' weights, bf16 (norms included: 0.1 MB)", 1)
put("acct_layer_ms", (C["matmul"]["us"] - head_g_us) / 1e3, "matmul time - the output layer", 3)
put("acct_layer_floor_ms", layer_bytes / bw * 1e3, "", 3)
put("acct_layer_gbps", layer_bytes / ((C["matmul"]["us"] - head_g_us) * 1e-6) / 1e9, "", 0)
put("acct_layer_pct", layer_bytes / bw / ((C["matmul"]["us"] - head_g_us) * 1e-6) * 100, "", 0)
put("acct_attn_ms", C["attention"]["us"] / 1e3, "", 3); put("acct_attn_n", C["attention"]["kernels"], "")
put("acct_attn_us_each", C["attention"]["us"] / C["attention"]["kernels"], "", 1)
put("acct_attn_floor_us", (bytes_step - wbytes) / bw * 1e6, "the 1.97 MB cache / 1,684 GB/s, all 24 layers together", 1)
put("acct_tiny_ms", (C["elementwise and norms"]["us"] + C["copy"]["us"]) / 1e3, "elementwise, norms and copies", 3)
put("acct_tiny_n", C["elementwise and norms"]["kernels"] + C["copy"]["kernels"], "")
G1 = [d for d in TR["decode"] if d["batch"] == 1][0]["graph"]
put("acct_gaps_ms", (G1["us_median"] - PG["kernel_us"]) / 1e3, "graph step (unrounded, runs json) - its kernels", 3)
put("pf64_cache_mb", 64 * 128 * 12288 / 1e6, "64 prompts x 128 positions x 12,288 bytes", 1)
put("pf64_floor_ms", (wbytes + 64 * 128 * 12288) / bw * 1e3, "weights read once + cache written, / DRAM read speed", 2)
put("train_bwd_tok_75ms", tflops * 1e12 / (4 * params) * 75e-3, "tokens per GPU whose backward pass (4 FLOPs per weight per token) at the measured peak lasts the 75 ms", 0)
put("q7_kv_mb", N["token_qwen7b"]["kv_bytes_per_token"] * 160 / 1e6, "7B KV cache, all 160 slots", 1)
put("q7_total_gb", N["token_qwen7b"]["decode"]["1"]["floor_ms"]["bytes"] / 1e9, "7B bytes per step: weights read (the untied input table only one row) + cache (numbers.json floor_ms.bytes)", 2)
put("q7_read_gb", N["token_qwen7b"]["weight_bytes_read_per_step"]["value"] / 1e9, "7B weights read per step", 2)
put("cpu_fma_tick_8", 8 * N["published"]["cpu_datasheet"]["fp32_flops_per_clock_per_core"] / 2, "8 cores x fp32 multiply-adds per tick per core (datasheet)", 0)
put("je_over_j64", J[2]["value"] / J[1]["value"], "eager batch 1 / graph batch 64 energy per token", 0)
put("acct_mm_ms", C["matmul"]["us"] / 1e3, "", 3)
put("acct_without_tiny_ms", D1["graph_ms"]["value"] - (C["elementwise and norms"]["us"] + C["copy"]["us"]) / 1e3, "graph step - tiny kernels", 2)
put("acct_without_tiny_x", (D1["graph_ms"]["value"] - (C["elementwise and norms"]["us"] + C["copy"]["us"]) / 1e3) / D1["floor_ms"]["value"], "", 1)
P64 = graph_profile(64)["by_category"]
put("b64_mm_ms", P64["matmul"]["us"] / 1e3, "batch 64 graph profile", 2); put("b64_mm_n", P64["matmul"]["kernels"], "")
put("b64_mm_pct", wbytes / bw / (P64["matmul"]["us"] * 1e-6) * 100, "988 MB at the measured speed / matmul time", 0)
put("b64_tiny_ms", (P64["elementwise and norms"]["us"] + P64["copy"]["us"]) / 1e3, "", 2)
put("b64_attn_ms", P64["attention"]["us"] / 1e3, "", 2)
put("launch_pred_ms", L["us_per_kernel_eager"]["value"] * K["n"] / 1e3, "1,205 x the bare launch (2.63 us): a lower bound", 2)
put("wall_us_per_kernel", e["wall_ms"]["median"] * 1e3 / K["n"], "eager step wall time / kernels", 2)
json.dump(out, open(os.path.join(HERE, "out", "l0.json"), "w"), indent=1)
js = {k: v["value"] for k, v in out.items()}
with open(os.path.join(HERE, "..", "parts", "22_js_l0_data.js"), "w") as f:
    f.write("// ---- lesson 0 data: written by src/lesson0/l0_numbers.py from the world's numbers and out/issue.json; do not edit by hand ----\n")
    f.write("window.L0D=" + json.dumps(js, separators=(",", ":")) + ";\n")
for k, v in out.items():
    if k not in ("batch", "ar_points"):
        print(f"{k:22s} {v['value']}")
