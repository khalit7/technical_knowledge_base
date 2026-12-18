"""lesson_numbers.py: every number lesson 6's Reading tab prints, with how it was made (stdlib only).

Inputs: the course world's numbers.json and published.json (../../src/world/), this page's runs (runs/l6_train.json,
runs/l6_profile.json), the 0.5B guest's config (shapes below, from Hugging Face, Qwen/Qwen2.5-0.5B-Instruct config.json),
and dated prices (PRICES). Writes out/l6.json and parts/22_js_l6_data.js (window.L6).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "../../src/world")
NUM = json.load(open(os.path.join(WORLD, "numbers.json")))
PUB = json.load(open(os.path.join(WORLD, "published.json")))
TRAIN = json.load(open(os.path.join(HERE, "runs/l6_train.json")))
PROF = json.load(open(os.path.join(HERE, "runs/l6_profile.json")))

# Dated prices, read 2026-12-18 (on-demand, per GPU-hour, before tax)
PRICES = {
    "rtx5090_runpod": {"usd_h": 1.39, "src": "RunPod pricing page, Secure Cloud, RTX 5090 ('Updated December 15, 2026'), read 2026-12-18"},
    "h100_lambda": {"usd_h": 4.59, "src": "Lambda pricing page, 8-GPU 'NVIDIA HGX H100' instance, per GPU-hour, read 2026-12-18"},
    "b200_lambda": {"usd_h": 7.69, "src": "Lambda pricing page, 8x HGX B200 instance, per GPU-hour, read 2026-12-18"},
}
QWEN25_TOKENS = 18e12  # Qwen2.5 technical report (arXiv 2412.15115): pre-training data scaled to 18 trillion tokens
LLAMA405_N, LLAMA405_D = 405.85e9, 15.6e12  # parameters (config) and tokens (Llama 3 paper), as on the old page
LLAMA405_CARD_H = 30.84e6  # Llama 3.1 model card, 405B training GPU-hours (H100-80GB)

# The 0.5B guest's shapes (config.json)
L, d, H, KVH, HD, I, V = 24, 896, 14, 2, 64, 4864, 151936
t = NUM["token_qwen0_5b"]
P = t["params"]
emb = V * d
attn_proj = L * (d * d * 2 + d * KVH * HD * 2)
attn_bias = L * (d + 2 * KVH * HD)
mlp = L * 3 * d * I
norms = L * 2 * d + d
assert attn_proj + attn_bias + mlp + emb + norms == P, "parts do not add up to the parameter count"
body = P - emb
attn_flops_per_pos = 2 * 2 * H * HD * L  # QK and AV, one multiply-add (2 FLOPs) each, per cached position: 86,016
ctx = t["prompt_tokens"] + 1  # 129 positions (the prompt and the new token)

PEAK_DS, CLK_DS = 209.5, 2407  # datasheet bf16 dense (FP32 accumulate) at the boost clock, TFLOP/s and MHz
ROOF = NUM["roofline"]["tensor_bf16"]["compute_roof_tflops"]["value"] if isinstance(NUM["roofline"]["tensor_bf16"].get("compute_roof_tflops"), dict) else 220.7
BW = NUM["memory"]["dram_read_gbps"]["value"]  # 1,684
BW_DS = 1792.0

n = {}
def put(k, v, how):
    n[k] = {"value": v, "how": how}

# ---- section 1: FLOPs per token (forward)
put("params", P, "world numbers.json token_qwen0_5b.params (tied table counted once)")
put("emb_params", emb, "151,936 x 896")
put("body_params", body, "params - table")
put("attn_proj_params", attn_proj + attn_bias, "24 x (q, k, v, o weights and q, k, v biases)")
put("mlp_params", mlp, "24 x 3 x 896 x 4,864")
put("norm_params", norms, "48 RMSNorm scales + the final one")
put("fwd_mflop_attn_proj", 2 * (attn_proj + attn_bias) / 1e6, "2 x params")
put("fwd_mflop_mlp", 2 * mlp / 1e6, "2 x params")
put("fwd_mflop_head", 2 * emb / 1e6, "2 x the shared table: the output layer multiplies all of it")
put("fwd_mflop_norms", 2 * norms / 1e6, "about 2 per scale (a multiply; the sums are left out)")
put("attn_flops_per_pos", attn_flops_per_pos, "2 x 2 x 14 heads x 64 x 24 layers")
put("fwd_mflop_attn_core", attn_flops_per_pos * ctx / 1e6, "86,016 x 129 positions")
dec = 2 * P + attn_flops_per_pos * ctx
put("decode_gflop", dec / 1e9, "2 x params + attention over 129 positions (lesson 4's 0.999)")
put("two_n_gflop", 2 * P / 1e9, "2N")
# 7B (lesson 4's count)
q7 = NUM["token_qwen7b"]
n7 = 7070.6e6
put("n7_mult", n7, "Qwen2.5-7B's 7,615.6 M weights less its untied 545.0 M input table (lesson 4)")
put("decode7_gflop", (2 * n7 + 401408 * ctx) / 1e9, "lesson 4")

# ---- prefill (world: logits for the last position only; no attention counted in the world's matmul FLOPs)
pre_tok = 2 * body  # per prompt token through the 24 layers
pre_prompt = 128 * pre_tok + 2 * emb  # one 128-token prompt, logits for its last position
put("prefill_gflop_per_token", pre_tok / 1e9, "2 x body params")
put("prefill_gflop_prompt", pre_prompt / 1e9, "128 x 2 x body + 2 x table (last position only)")
pf = t["prefill"]
for b in ("1", "8", "64"):
    ms = pf[b]["ms"]["value"]
    fl = int(b) * pre_prompt
    put(f"prefill_{b}_ms", ms, "world measured, eager, use_cache=False")
    put(f"prefill_{b}_tps", pf[b]["tokens_per_s"]["value"], "world measured")
    put(f"prefill_{b}_tflops", fl / (ms / 1e3) / 1e12, "FLOPs / time")
    put(f"prefill_{b}_floor_ms", max(fl / (ROOF * 1e12), t["weight_bytes"] / (BW * 1e9)) * 1e3, "max(FLOPs / 220.7, weights / 1,684)")
put("prefill_ceiling_tps", ROOF * 1e12 / pre_tok, "220.7 TFLOP/s / FLOPs per prompt token (compute-bound ceiling)")
put("prefill_64_of_roof", n["prefill_64_tflops"]["value"] / ROOF, "")
put("prefill_64_mfu", n["prefill_64_tflops"]["value"] / PEAK_DS, "against the datasheet 209.5")

# ---- section 2: training FLOPs (counted on the bench)
rows = {(r["batch"], r["seq"], r["compiled"]): r for r in TRAIN["rows"]}
r1 = rows[(4, 1024, False)]; r4 = rows[(1, 4096, False)]; rc = rows[(4, 1024, True)]
for tag, r in (("s1k", r1), ("s4k", r4)):
    by = r["flops_by_op"]; tok = r["tokens"]
    mm = by.get("mm", 0) + by.get("addmm", 0)
    af = by.get("_scaled_dot_product_flash_attention", 0); ab = by.get("_scaled_dot_product_flash_attention_backward", 0)
    put(f"{tag}_gflop_tok", r["flops_counted"] / tok / 1e9, "PyTorch FlopCounterMode, one forward and backward / tokens")
    put(f"{tag}_mm_gflop_tok", mm / tok / 1e9, "matmuls (mm, addmm) / tokens")
    put(f"{tag}_attn_f_gflop_tok", af / tok / 1e9, "attention forward, full square")
    put(f"{tag}_attn_b_gflop_tok", ab / tok / 1e9, "attention backward, full square")
    put(f"{tag}_over_6n", r["flops_counted"] / tok / (6 * P), "counted / 6N")
    put(f"{tag}_attn_b_over_f", ab / af, "backward / forward attention")
    put(f"{tag}_step_tflop", r["flops_counted"] / 1e12, "per step")
put("six_n_gflop", 6 * P / 1e9, "6 x 494.03 M")
put("mm_over_6n", n["s1k_mm_gflop_tok"]["value"] / n["six_n_gflop"]["value"], "matmuls counted / 6N")
put("qwen_tokens", QWEN25_TOKENS, "Qwen2.5 report: 18 trillion tokens")
C = 6 * P * QWEN25_TOKENS
put("qwen_C", C, "6 N D")

# ---- section 3: MFU
def mfu_row(tag, r):
    s = r["s_per_call"]["median"]; tel = r["telemetry"]; mhz = tel["sm_mhz_median"]
    tps = r["tokens"] / s
    counted = r["flops_counted"] / s / 1e12
    sixn = tps * 6 * P / 1e12
    peak_clk = PEAK_DS * mhz / CLK_DS
    put(f"{tag}_ms", s * 1e3, "median of 5 repeats of about 4 s")
    put(f"{tag}_tps", tps, "tokens / step time")
    put(f"{tag}_mhz", mhz, "median SM clock over the timed window")
    put(f"{tag}_w", tel["power_w_median"], "median board power reading over the window")
    put(f"{tag}_spread", r["s_per_call"]["spread"], "")
    put(f"{tag}_tflops_counted", counted, "counted FLOPs / time")
    put(f"{tag}_tflops_6n", sixn, "6N x tokens / time")
    put(f"{tag}_mfu", counted / PEAK_DS, "counted, against datasheet 209.5")
    put(f"{tag}_mfu_6n", sixn / PEAK_DS, "6N, against datasheet 209.5")
    put(f"{tag}_peak_clk", peak_clk, "209.5 x MHz / 2,407")
    put(f"{tag}_frac_clk", counted / peak_clk, "counted, against the peak at the clock held")
    put(f"{tag}_frac_roof", counted / ROOF, "counted, against the measured 220.7")
    put(f"{tag}_peak_mem_gib", r["peak_mem_bytes"] / 2**30, "torch.cuda.max_memory_allocated")
mfu_row("s1k", r1); mfu_row("s4k", r4)
s = rc["s_per_call"]["median"]
put("cmp_ms", s * 1e3, ""); put("cmp_tps", 4096 / s, ""); put("cmp_mhz", rc["telemetry"]["sm_mhz_median"], ""); put("cmp_w", rc["telemetry"]["power_w_median"], "")
put("cmp_mfu", r1["flops_counted"] / s / 1e12 / PEAK_DS, "same counted FLOPs as eager")
put("cmp_mfu_6n", 4096 / s * 6 * P / 1e12 / PEAK_DS, "")
# causal half: the kernel skips about half the score square
for tag, r in (("s1k", r1), ("s4k", r4)):
    by = r["flops_by_op"]; att = by.get("_scaled_dot_product_flash_attention", 0) + by.get("_scaled_dot_product_flash_attention_backward", 0)
    half = (r["flops_counted"] - att / 2) / r["s_per_call"]["median"] / 1e12
    put(f"{tag}_mfu_causal", half / PEAK_DS, "attention counted at half the square")
# the step accounted (profile run)
pr = PROF["kernel_us_per_step_by_category"]; pk = PROF["kernels_per_step_by_category"]
ps = PROF["step_timed"]
put("prof_ms", ps["s_per_call"]["median"] * 1e3, "same step, timed in the profiling process before the profile")
put("prof_mhz", ps["telemetry"]["sm_mhz_median"], ""); put("prof_w", ps["telemetry"]["power_w_median"], "")
mm_fl = r1["flops_by_op"]["mm"] + r1["flops_by_op"]["addmm"]
att_fl = r1["flops_by_op"]["_scaled_dot_product_flash_attention"] + r1["flops_by_op"]["_scaled_dot_product_flash_attention_backward"]
for k, nm in (("matmul", "mm"), ("attention", "att"), ("elementwise and norms", "elt"), ("copy", "copy"), ("optimizer", "opt")):
    put(f"prof_{nm}_ms", pr[k] / 1e3, "PyTorch profiler, kernel time per step (mean of 5 steps)")
    put(f"prof_{nm}_n", pk[k], "kernels per step")
put("prof_kernels_ms", PROF["kernel_us_per_step_total"] / 1e3, "")
put("prof_gap_ms", n["prof_ms"]["value"] - PROF["kernel_us_per_step_total"] / 1e3, "step time - summed kernel time")
put("prof_mm_tflops", mm_fl / (pr["matmul"] / 1e6) / 1e12, "matmul FLOPs / matmul kernel time")
put("prof_mm_floor_ms", mm_fl / (ROOF * 1e12) * 1e3, "matmul FLOPs / 220.7")
put("prof_att_floor_ms", att_fl / 2 / (ROOF * 1e12) * 1e3, "causal half of the counted attention / 220.7")
opt_bytes = 28 * P  # fused AdamW: read param, grad, m, v (fp32); write param, m, v
put("opt_bytes", opt_bytes, "28 bytes per parameter")
put("opt_floor_ms", opt_bytes / (BW * 1e9) * 1e3, "28 x 494.03 M / 1,684 GB/s")
put("step_floor_ms", r1["flops_counted"] / (ROOF * 1e12) * 1e3, "counted FLOPs / 220.7")
# Review round 1: one convention for the main line: attention counted by its causal half (the work the kernel does)
caus_tok = (r1["flops_counted"] - att_fl / 2) / 4096
put("s1k_gflop_tok_causal", caus_tok / 1e9, "6N-matmuls + attention at half the square, per token")
caus_tf = (r1["flops_counted"] - att_fl / 2) / r1["s_per_call"]["median"] / 1e12
put("s1k_tflops_causal", caus_tf, "causal-count FLOPs / step time")
put("s1k_step_tflop_causal", (r1["flops_counted"] - att_fl / 2) / 1e12, "per step, causal count")
put("s1k_frac_clk_causal", caus_tf / n["s1k_peak_clk"]["value"], "causal count, against the peak at the clock held")
put("s1k_frac_roof_causal", caus_tf / ROOF, "causal count, against the measured 220.7")
put("cmp_mfu_causal", (r1["flops_counted"] - att_fl / 2) / s / 1e12 / PEAK_DS, "compiled step, causal count")
put("prof_att_tflop_causal", att_fl / 2 / 1e12, "attention's causal half per step")
put("step_floor_sum_ms", n["prof_mm_floor_ms"]["value"] + n["prof_att_floor_ms"]["value"] + n["opt_floor_ms"]["value"],
    "sum of the named rows' floors: matmuls and causal attention at 220.7, the optimizer's bytes at 1,684")
put("step_ceiling_tps", 4096 / (n["step_floor_sum_ms"]["value"] / 1e3), "4,096 tokens / the summed floor")

# ---- section 4: decode, ceilings and MBU
dd = t["decode"]
dec_rows = []
for b in ("1", "2", "4", "8", "16", "32", "64"):
    x = dd[b]; fl = x["floor_ms"]
    ceil = int(b) / (fl["value"] / 1e3)
    meas = x["tokens_per_s_graph"]["value"]
    dec_rows.append([int(b), meas, round(ceil), x["graph_ms"]["value"], fl["value"]])
put("dec_rows", dec_rows, "batch, measured tokens/s (graph), ceiling = batch / floor, graph ms, floor ms")
b1 = dd["1"]; b64 = dd["64"]
put("dec1_ms", b1["graph_ms"]["value"], ""); put("dec1_floor", b1["floor_ms"]["value"], ""); put("dec1_eager", b1["eager_ms"]["value"], "")
put("dec1_bytes", b1["floor_ms"]["bytes"], ""); put("dec1_mhz", b1["graph_ms"]["sm_mhz"], ""); put("dec1_w", b1["graph_ms"]["power_w"], "")
put("dec1_tps", b1["tokens_per_s_graph"]["value"], ""); put("dec1_ceiling", 1 / (b1["floor_ms"]["value"] / 1e3), "")
gbs = b1["floor_ms"]["bytes"] / (b1["graph_ms"]["value"] / 1e3) / 1e9
put("dec1_gbps", gbs, "bytes / graph time")
put("dec1_mbu_ds", gbs / BW_DS, "against the datasheet 1,792 GB/s")
put("dec1_mbu_meas", gbs / BW, "against the measured 1,684 GB/s")
put("dec1_mfu", dec / (b1["graph_ms"]["value"] / 1e3) / 1e12 / PEAK_DS, "decode FLOPs / time / 209.5")
put("dec64_ms", b64["graph_ms"]["value"], ""); put("dec64_floor", b64["floor_ms"]["value"], ""); put("dec64_tps", b64["tokens_per_s_graph"]["value"], "")
put("dec64_bytes", b64["floor_ms"]["bytes"], ""); put("dec64_ceiling", 64 / (b64["floor_ms"]["value"] / 1e3), "")
put("dec64_compute_ms", 64 * dec / (ROOF * 1e12) * 1e3, "64 x 0.999 GFLOP / 220.7")
put("dec64_mbu_ds", b64["floor_ms"]["bytes"] / (b64["graph_ms"]["value"] / 1e3) / 1e9 / BW_DS, "")
put("kv_per_token", t["kv_bytes_per_token"], ""); put("kv_160", t["kv_bytes_per_token"] * 160, "")
d7 = q7["decode"]["1"]
put("dec7_ms", d7["graph_ms"]["value"], ""); put("dec7_floor", d7["floor_ms"]["value"], "")
put("dec7_tps", d7["tokens_per_s_graph"]["value"], "")
g7 = d7["floor_ms"]["bytes"] / (d7["graph_ms"]["value"] / 1e3) / 1e9
put("dec7_mbu_ds", g7 / BW_DS, ""); put("dec7_mbu_meas", g7 / BW, "")
put("dec7_64_tps", q7["decode"]["64"]["tokens_per_s_graph"]["value"], "")
put("pre7_64_tps", q7["prefill"]["64"]["tokens_per_s"]["value"], "")
# one request: a 128-token prompt and a 100-token answer, batch 1
put("req_ms", n["prefill_1_ms"]["value"] + 100 * b1["graph_ms"]["value"], "TTFT + 100 x TPOT")

# ---- section 5: costing a training run
tps_c = n["cmp_tps"]["value"]
sec = QWEN25_TOKENS / tps_c
put("bench_years", sec / 3.156e7, "18e12 / compiled tokens per second, one GPU")
put("bench_gpu_h", sec / 3600, "")
put("bench_usd", sec / 3600 * PRICES["rtx5090_runpod"]["usd_h"], "GPU-hours x $1.39")
put("bench_mfu_6n", n["cmp_mfu_6n"]["value"], "6N MFU of the compiled step")
h100 = PUB["h100_sxm"]["bf16_dense_tflops"]
b200 = PUB["b200"]["bf16_dense_tflops"]
for nm, pk_, pr_ in (("h100", h100, "h100_lambda"), ("b200", b200, "b200_lambda")):
    gh = C / (pk_ * 1e12 * 0.40) / 3600
    put(f"{nm}_gpu_h", gh, "6ND / (peak x 40% MFU) / 3,600")
    put(f"{nm}_usd", gh * PRICES[pr_]["usd_h"], "GPU-hours x price")
    put(f"{nm}_usd_goodput", gh * PRICES[pr_]["usd_h"] / 0.9, "/ 90% goodput")
    put(f"{nm}_gpus_30d", gh / 0.9 / 720, "GPU-hours / goodput / 720 h")
put("bench_gpu_h_formula", C / (PEAK_DS * 1e12 * n["bench_mfu_6n"]["value"]) / 3600, "same through 6ND / (209.5 x MFU)")
Cl = 6 * LLAMA405_N * LLAMA405_D
put("llama_C", Cl, "6 x 405.85e9 x 15.6e12")
put("llama_gpu_h", Cl / 400e12 / 3600, "at Table 4's 400 TFLOP/s per GPU")
put("llama_card_h", LLAMA405_CARD_H, "model card")
put("llama_card_ratio", LLAMA405_CARD_H / (Cl / 400e12 / 3600), "")
put("llama_usd", Cl / 400e12 / 3600 * PRICES["h100_lambda"]["usd_h"], "at $4.59")
put("llama_days", Cl / 400e12 / 16384 / 86400, "on 16,384 GPUs")

# ---- section 6: costing a serving fleet
price = PRICES["rtx5090_runpod"]["usd_h"]
fleet = []
for b, meas, ceil, ms, fl in dec_rows:
    fleet.append([b, meas, price / (meas * 3600) * 1e6, price / (ceil * 3600) * 1e6])
put("fleet_rows", fleet, "batch, tokens/s, $ per million tokens measured, $ at the ceiling")
put("usd_m_b1", fleet[0][2], ""); put("usd_m_b64", fleet[-1][2], "")
put("usd_m_ratio", fleet[0][2] / fleet[-1][2], "")
put("usd_m_7b_b64", price / (n["dec7_64_tps"]["value"] * 3600) * 1e6, "")
put("usd_m_7b_b1", price / (n["dec7_tps"]["value"] * 3600) * 1e6, "")
demand = 100000
put("demand_tps", demand, "illustrative: 100,000 output tokens a second")
put("fleet_05b", demand / n["dec64_tps"]["value"], "GPUs at batch 64")
put("fleet_7b", demand / n["dec7_64_tps"]["value"], "GPUs at batch 64")
put("fleet_05b_b1", demand / n["dec1_tps"]["value"], "GPUs at batch 1")
jt = NUM["power"]["joules_per_token"]
put("mj_b1", jt[0]["value"], "world power.json"); put("mj_b64", jt[1]["value"], "world power.json")
put("w_b1", jt[0]["power_w"], ""); put("w_b64", jt[1]["power_w"], "")
put("wh_per_m_b64", jt[1]["value"] * 1e-3 * 1e6 / 3600, "mJ x 1e6 / 3,600 J per Wh")
put("wh_per_m_b1", jt[0]["value"] * 1e-3 * 1e6 / 3600, "")
put("prices", PRICES, "")

out = {k: v["value"] for k, v in n.items()}
# ---- At scale (review round 1): Llama 3.1 8B with its untied input table only looked up (config: 128,256 x 4,096, 32 layers, 8 KV heads of 128)
L8P, L8V, L8H = 8030261248, 128256, 4096
L8N = L8P - L8V * L8H
put("l8_N", L8N, "8,030,261,248 - 128,256 x 4,096 (input table looked up, not multiplied)")
kv_tok8 = 32 * 8 * 128 * 2 * 2
put("l8_kv_seq_gb", kv_tok8 * 4096 / 1e9, "32 layers x 8 KV heads x 128 x (K, V) x 2 bytes x 4,096 positions")
for B in (1, 64):
    by = 2 * L8N + B * (L8H * 2 + kv_tok8 * 4096)    # weights read once, one table row and one cache per sequence
    t8 = by / 3.35e12
    put(f"l8_b{B}_ms", t8 * 1e3, "bytes / 3.35 TB/s (H100 SXM)")
    put(f"l8_b{B}_tps", B / t8, "batch / step time")
    put(f"l8_b{B}_usd_m", 4.59 / (B / t8 * 3600) * 1e6, "at $4.59 per GPU-hour")
put("l8_weights_gb", 2 * L8N / 1e9, "bf16 weights read per decode step")
put("l8_usd_ratio", n["l8_b1_usd_m"]["value"] / n["l8_b64_usd_m"]["value"], "")
C8 = 6 * L8N * 15e12
put("l8_C", C8, "6 N D, 15T tokens")
put("l8_gpuh_40", C8 / (989.5e12 * 0.4) / 3600, "H100 at 40% MFU")
put("l8_card_ratio", 1.46e6 / n["l8_gpuh_40"]["value"], "model card 1.46M H100-hours / estimate")
# ---- Review round 3: model FLOPs by PaLM's convention (attention backward = 2 x forward, causal half); the counter's 2.5 x
# includes the fused kernel's recomputed scores, hardware work (HFU side)
for tag, r, tok in (("s1k", r1, 4096), ("s4k", r4, 4096)):
    by = r["flops_by_op"]
    af = by["_scaled_dot_product_flash_attention"] / tok
    mm_t = (by["mm"] + by["addmm"]) / tok
    mod = mm_t + 3 * af / 2
    put(f"{tag}_gflop_tok_model", mod / 1e9, "matmuls + attention forward and 2 x backward, causal half")
    put(f"{tag}_mfu_model", n[f"{tag}_tps"]["value"] * mod / 1e12 / PEAK_DS, "MFU, PaLM convention, causal half, datasheet 209.5")
put("s1k_tflops_model", n["s1k_tps"]["value"] * n["s1k_gflop_tok_model"]["value"] / 1e3, "")
put("s1k_frac_clk_model", n["s1k_tflops_model"]["value"] / n["s1k_peak_clk"]["value"], "model FLOPs against the peak at the clock held")
put("s1k_frac_roof_model", n["s1k_tflops_model"]["value"] / ROOF, "model FLOPs against the measured 220.7")
put("s1k_hfu", n["s1k_mfu_causal"]["value"], "hardware FLOPs (with the recomputed scores, causal half) / 209.5")
put("cmp_mfu_model", n["cmp_tps"]["value"] * n["s1k_gflop_tok_model"]["value"] / 1e3 / PEAK_DS, "compiled step, model FLOPs")
put("s1k_meas_over_ceiling", n["s1k_tps"]["value"] / n["step_ceiling_tps"]["value"], "35,788 / the summed-floor rate")
put("s1k_mfu_fullsq_counter", n["s1k_mfu"]["value"], "PyTorch counter as is: full square, 2.5 x backward")
put("prof_mm_frac_clk", n["prof_mm_tflops"]["value"] / (PEAK_DS * n["prof_mhz"]["value"] / 2407), "matmul rate / peak at the 2,910 MHz held")
put("dec7_mfu", 14.192981632e9 / (n["dec7_ms"]["value"] / 1e3) / 1e12 / PEAK_DS, "7B batch-1 decode MFU")
put("dec64_mbu_ds_rd", n["dec64_mbu_ds"]["value"], "")
be_b = (QWEN_C_ := n["qwen_C"]["value"]) / (2250e12) / 3600 * 7.69 / n["bench_usd"]["value"]
be_h = QWEN_C_ / (989.5e12) / 3600 * 4.59 / n["bench_usd"]["value"]
put("breakeven_mfu_b200", be_b, "MFU at which the B200 bill equals the bench's measured bill")
put("breakeven_mfu_h100", be_h, "MFU at which the H100 bill equals the bench's measured bill")
put("s1k_mm_share_model", (n["s1k_gflop_tok_model"]["value"] - 1.5 * n["s1k_attn_f_gflop_tok"]["value"]) / n["s1k_gflop_tok_model"]["value"], "matmul share of model FLOPs")
MM_TOK = n["s1k_gflop_tok_model"]["value"] - 1.5 * n["s1k_attn_f_gflop_tok"]["value"]   # the matmuls' counted 6N per token, GFLOP
put("attn_add_1k_model", 1.5 * n["s1k_attn_f_gflop_tok"]["value"] / MM_TOK, "attention over 6N at 1,024, causal, PaLM convention")
put("attn_add_4k_model", 1.5 * n["s4k_attn_f_gflop_tok"]["value"] / MM_TOK, "attention over 6N at 4,096, causal, PaLM convention")
put("dec1_bytes_ms_l3", 990031616 / 1686e9 * 1e3, "the step's bytes at lesson 3's 1,686 GB/s")
put("dec1_w_from_mj", n["mj_b1"]["value"] / n["dec1_ms"]["value"], "573.8 mJ over 2.404 ms")
put("dec1_time_ratio_bytes", n["dec1_ms"]["value"] / (990031616 / 1686e9 * 1e3), "")
put("dec64_cache_add", (n["dec64_bytes"]["value"] - n["dec1_bytes"]["value"]) / n["dec1_bytes"]["value"], "64 caches' bytes over batch 1's bytes")
put("dec64_cache_ms", n["dec64_floor"]["value"] - n["dec1_floor"]["value"], "the caches' bytes at 1,684 GB/s")
put("s1k_model_at_roof_ms", 4096 * n["s1k_gflop_tok_model"]["value"] * 1e9 / (ROOF * 1e12) * 1e3, "a step's model FLOPs at the measured roof")
put("s1k_floor_minus_model_ms", n["step_floor_sum_ms"]["value"] - n["s1k_model_at_roof_ms"]["value"], "what the floor credits beyond model FLOPs: optimizer bytes, attention at the hardware count")
put("dec1_j_dram_l3", 990031616 * 238e-12, "lesson 3's 238 pJ per DRAM byte x the step's bytes")
json.dump(n, open(os.path.join(HERE, "out/l6.json"), "w"), indent=1)
with open(os.path.join(HERE, "parts/22_js_l6_data.js"), "w") as f:
    f.write("// written by src/lesson_numbers.py from the world's numbers and this page's runs; do not edit by hand\n")
    f.write("window.L6=" + json.dumps(out, separators=(",", ":")) + ";\n")
if __name__ == "__main__":
    for k, v in n.items():
        val = v["value"]
        if isinstance(val, float):
            val = f"{val:.6g}"
        print(k, "=", str(val)[:200])
