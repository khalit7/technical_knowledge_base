"""l1_numbers.py: every number lesson 1 prints, derived from the course world and this page's runs (run by build.sh).

Inputs (read only): ../../../src/world/numbers.json and published.json (the world's canonical and published numbers),
../runs/l1_toy.json, ../runs/l1_toy_parts.json and ../runs/l1_vllm.json (this page's runs; scripts beside this file).
Outputs: ../out/l1.json (every derived number, with how) and ../parts/22_js_pd_data.js (window.PD, the figures' data).
Rounding is decimal half-up (exact, the same in every Python), as the printed numbers are.
FLOP counts leave attention out unless a key says otherwise (2 FLOPs per multiplied weight per token).
"""
import json, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
W = os.path.normpath(os.path.join(SRC, "..", "..", "src", "world"))
N = json.load(open(os.path.join(W, "numbers.json")))
P = json.load(open(os.path.join(W, "published.json")))
TOY = json.load(open(os.path.join(SRC, "runs", "l1_toy.json")))
VL = json.load(open(os.path.join(SRC, "runs", "l1_vllm.json")))
PARTS_P = os.path.join(SRC, "runs", "l1_toy_parts.json")
PARTS = json.load(open(PARTS_P)) if os.path.exists(PARTS_P) else None


def nv(key):
    x = N[key]
    return x["value"] if isinstance(x, dict) and "value" in x else x


def rd(v, d=2):
    q = Decimal(1).scaleb(-d)
    return float(Decimal(repr(v)).quantize(q, rounding=ROUND_HALF_UP))


o = {}
GB = 1e9
BW = 1684.0                     # GB/s, the bench's measured DRAM read (hardware world)
PEAK = 220.7                    # TFLOP/s, the bench's measured bf16 matmul (hardware world)
# --- the 7B (world: model.7B.*; config: 28 layers, width 3,584, 4 KV heads of 128, vocabulary table 152,064 rows)
mult = nv("model.7B.params_check") - 152064 * 3584   # multiplied weights: all but the input table (7,070,619,136)
out_layer = 152064 * 3584
o["mult_gb"] = rd(nv("model.7B.multiplied_gb"), 2)
o["floor_ms"] = rd(nv("model.7B.floor_ms"), 2)
o["kv_b"] = nv("model.7B.kv_bytes_per_token")
o["kv_b_05"] = nv("model.0.5B.kv_bytes_per_token")
o["kv_b_14"] = nv("model.14B.kv_bytes_per_token")
gflop_dec = 2 * mult / 1e9
gflop_pre = 2 * (mult - out_layer) / 1e9
o["gflop_decode"] = rd(gflop_dec, 2)
o["gflop_prompt"] = rd(gflop_pre, 2)
o["ms_per_prompt_token_arith"] = rd(gflop_pre / PEAK / 1e3 * 1e3, 3)        # GFLOP / (TFLOP/s) = ms
o["ms_per_decode_token_arith"] = rd(gflop_dec / PEAK, 3)
o["cross_prompt"] = rd(nv("model.7B.floor_ms") / (gflop_pre / PEAK), 0)
# --- desk, one user (world: vllm.one.*)
o["ttft"] = rd(nv("vllm.one.ttft_ms.median"), 1)
o["prefill512"] = rd(nv("vllm.one.phase.request_prefill_time_seconds_mean_ms"), 1)
o["server_ttft"] = rd(nv("vllm.one.phase.time_to_first_token_seconds_mean_ms"), 1)
o["queue_ms"] = rd(nv("vllm.one.phase.request_queue_time_seconds_mean_ms"), 3)
o["tpot"] = rd(nv("vllm.one.tpot_ms.median"), 2)
o["itl_med"] = rd(nv("vllm.one.itl_ms.median"), 2)
o["itl_p99"] = rd(nv("vllm.one.itl_ms.p99"), 2)
o["itl_max"] = rd(nv("vllm.one.itl_ms.max"), 1)
o["e2e"] = rd(nv("vllm.one.e2e_ms.median"), 0)
o["c64_tpot_med"] = rd(nv("vllm.sweep.c64.tpot_ms.median"), 1)
o["c64_tpot_p99"] = rd(nv("vllm.sweep.c64.tpot_ms.p99"), 1)
o["c64_itl_med"] = rd(nv("vllm.sweep.c64.itl_ms.median"), 1)
o["c64_itl_p99"] = rd(nv("vllm.sweep.c64.itl_ms.p99"), 0)
o["c64_ttft_p99"] = rd(nv("vllm.sweep.c64.ttft_ms.p99"), 0)
o["c64_first_wave_steps"] = 64 * 512 // 2048
o["c64_itl_max"] = rd(nv("vllm.sweep.c64.itl_ms.max"), 0)
pre512 = nv("vllm.one.phase.request_prefill_time_seconds_mean_ms")
tp = nv("vllm.one.tpot_ms.median")
o["per_prompt_token"] = rd(pre512 / 512, 3)
o["ratio_token_cost"] = rd(tp / (pre512 / 512), 0)
o["prefill512_tflop"] = rd(512 * gflop_pre / 1e3, 2)
o["prefill512_rate"] = rd(512 * gflop_pre / pre512, 0)                         # GFLOP / ms = TFLOP/s
o["prefill512_frac"] = rd(512 * gflop_pre / pre512 / PEAK, 2)
o["rule512"] = rd(max(nv("model.7B.floor_ms"), 512 * gflop_pre / PEAK), 1)
o["rule512_frac"] = rd(max(nv("model.7B.floor_ms"), 512 * gflop_pre / PEAK) / pre512, 2)
o["decode_rate"] = rd(gflop_dec / tp, 2)
o["decode_frac_pct"] = rd(gflop_dec / tp / PEAK * 100, 2)
o["rate_ratio"] = rd((512 * gflop_pre / pre512) / (gflop_dec / tp), 0)
o["floor_frac"] = rd(nv("model.7B.floor_ms") / tp, 2)
o["above_floor"] = rd(tp - nv("model.7B.floor_ms"), 2)
o["above_rule"] = rd(tp - (mult * 2 + 512 * o["kv_b"]) / (BW * GB) * 1e3, 2)
# attention arithmetic in a causal prefill of n tokens: QK and AV, n^2 / 2 pairs each, 2 FLOPs per multiply-add,
# width 3,584 (28 heads x 128), 28 layers: 2 x 28 x 3,584 x n^2 FLOPs
att = lambda n: 2 * 28 * 3584 * n * n / 1e9                                   # GFLOP
o["att512_gflop"] = rd(att(512), 1)
o["att8192_tflop"] = rd(att(8192) / 1e3, 1)
o["lin8192_tflop"] = rd(8192 * gflop_pre / 1e3, 1)
o["att8192_share"] = rd(att(8192) / (att(8192) + 8192 * gflop_pre), 2)
# --- this page's prefill sweep (vLLM's request_prefill_time histogram, mean per request, median of 3 repeats)
pf = {int(k): v for k, v in VL["prefill"].items()}
o["pf"] = {k: rd(v["prefill_ms"], 1) for k, v in sorted(pf.items())}
o["pf_ttft"] = {k: rd(v["ttft_ms"], 1) for k, v in sorted(pf.items())}
o["pf_rate"] = {k: rd((k * gflop_pre + att(k)) / v["prefill_ms"], 0) for k, v in sorted(pf.items())}   # attention included
o["pf_rule"] = {k: rd(max(nv("model.7B.floor_ms"), k * gflop_pre / PEAK), 1) for k in sorted(pf)}
o["pf1_above_read"] = rd(pf[1]["prefill_ms"] - nv("model.7B.floor_ms"), 1)
o["intensity_per_token"] = rd(gflop_pre / nv("model.7B.multiplied_gb"), 2)
o["h200_cross"] = rd(P["h200_sxm_bf16_dense"]["value"] / P["h200_sxm_memory_bandwidth"]["value"] / (gflop_pre / nv("model.7B.multiplied_gb")), 0)
o["pf_rule_frac"] = {k: rd(o["pf_rule"][k] / pf[k]["prefill_ms"], 2) for k in sorted(pf)}
o["pf8192_rate"] = rd((8192 * gflop_pre + att(8192)) / pf[8192]["prefill_ms"], 0)
o["pf4096_pred"] = rd(4096 * gflop_pre / PEAK, 0)
# a 512-token request's 256-token answer WITHOUT a cache on the desk (estimate): token k (k = 2..256) would need a pass
# over 512 + k - 1 tokens; each pass's time interpolated linearly between this sweep's measured prefills (512, 768)
xs = sorted(pf)
def pf_at(n):
    for a, b in zip(xs, xs[1:]):
        if a <= n <= b:
            return pf[a]["prefill_ms"] + (pf[b]["prefill_ms"] - pf[a]["prefill_ms"]) * (n - a) / (b - a)
    raise ValueError(n)
nocache = pf[512]["prefill_ms"] + sum(pf_at(512 + k) for k in range(1, 256))
o["nocache_desk_s"] = rd(nocache / 1e3, 1)
o["pass767_ms"] = rd(pf_at(767), 1)
o["cache_desk_s"] = rd(nv("vllm.one.e2e_ms.median") / 1e3, 1)
# --- this page's context sweep (time per output token, 128 answer tokens, median of 3 repeats of 3 requests)
cx = {int(k): v for k, v in VL["context"].items()}
o["cx"] = {k: rd(v["tpot_ms"], 2) for k, v in sorted(cx.items())}
rise = lambda c: (c - 128) * o["kv_b"] / (BW * GB) * 1e3
o["cx_rule_rise"] = {k: rd(rise(k), 2) for k in sorted(cx)}
o["cx_meas_rise"] = {k: rd(cx[k]["tpot_ms"] - cx[128]["tpot_ms"], 2) for k in sorted(cx)}
o["cache_gb_32000"] = rd(32000 * o["kv_b"] / GB, 2)
o["floor_32000"] = rd((mult * 2 + 32000 * o["kv_b"]) / (BW * GB) * 1e3, 2)
o["cache_mb_512"] = rd(512 * o["kv_b"] / 1e6, 0)
o["kv_equal_weights_tokens"] = rd(mult * 2 / o["kv_b"], -2)
# --- KV size on the desk
GiB, MiB = 2 ** 30, 2 ** 20
srv = VL["server"]["from_log"]
o["kv_tokens"] = srv["kv_tokens"]
assert srv["kv_tokens"] == nv("vllm.sweep.server.kv_tokens")
o["kv_gib"] = rd(srv["kv_tokens"] * o["kv_b"] / GiB, 2)
o["weights_gib"] = srv["weights_gib"]
# vLLM 0.35.0's start-up log, memory-profile line (this run): "Free memory on device (30.71/31.36 GiB) ... Desired GPU memory
# utilization is (0.9, 28.22 GiB). Actual usage is 14.53 GiB for consumed memory (weights + non-torch), 0.53 GiB for peak activation,
# and 0.37 GiB for CUDAGraph memory"; the log itself sits outside the repo, so its numbers are written here
o["card_gib"] = 31.36
o["budget_gib"] = 28.22
o["nontorch_gib"] = rd(14.53 - srv["weights_gib"], 2)
o["other_gib"] = rd(28.22 - srv["weights_gib"] - srv["kv_tokens"] * o["kv_b"] / GiB, 2)
o["leftover_gib"] = rd(28.22 - 14.53 - 0.53 - 0.37 - srv["kv_tokens"] * o["kv_b"] / GiB, 2)
o["full_len_requests"] = rd(srv["kv_tokens"] / 32768, 2)
o["req768_mib"] = rd(768 * o["kv_b"] / MiB, 0)
o["req4096_mib"] = rd(4096 * o["kv_b"] / MiB, 0)
o["req32768_gib"] = rd(32768 * o["kv_b"] / GiB, 2)
o["u64x4096_gib"] = rd(64 * 4096 * o["kv_b"] / GiB, 1)
o["fit_4096"] = int(srv["kv_tokens"] // 4096)
o["mha_factor"] = 28 // 4
o["mha_kib"] = rd(7 * o["kv_b"] / 1024, 0)
o["mha_u64x4096_gib"] = rd(7 * 64 * 4096 * o["kv_b"] / GiB, 0)
o["kv_kib"] = rd(o["kv_b"] / 1024, 0)
o["u300x768_gib"] = rd(300 * 768 * o["kv_b"] / GiB, 1)
o["mha_fit_4096"] = int(srv["kv_tokens"] * o["kv_b"] // (7 * 4096 * o["kv_b"]))
o["b14_user_mib"] = rd(4096 * o["kv_b_14"] / MiB, 0)
o["b14_fit"] = int(srv["kv_tokens"] * o["kv_b"] // (4096 * o["kv_b_14"]))
o["b14_weights_gb"] = rd(nv("model.14B.multiplied_gb") + nv("model.14B.input_table_gb"), 1)
o["dec_bytes_1500_tb"] = rd(1500 * nv("model.7B.multiplied_gb") / 1e3, 1)
o["dec_s_1500"] = rd(1500 * nv("model.7B.multiplied_gb") / BW, 1)
o["max_tok_s"] = rd(BW / nv("model.7B.multiplied_gb"), 0)
o["meas_tok_s"] = rd(1000 / nv("vllm.one.tpot_ms.median"), 0)
o["kv_kib_05"] = rd(o["kv_b_05"] / 1024, 0)
o["kv_kib_14"] = rd(o["kv_b_14"] / 1024, 0)
o["toy_kv_bytes_512"] = TOY["kv_bytes_512"]
assert TOY["kv_bytes_per_token"] == o["kv_b_05"]
# published (world published.json): Llama 3.1 70B and DeepSeek-V3
l70 = P["llama31_70b_kv_cache_bytes_per_token_bf16_calc"]["value"]
o["l70_kib"] = rd(l70 / 1024, 0)
o["l70_128k_gib"] = rd(131072 * l70 / GiB, 1)
o["l70_100x4096_gib"] = rd(100 * 4096 * l70 / GiB, 0)
dsv3 = P["dsv3_mla_kv_elements_per_token_per_layer"]["value"] * P["dsv3_layers"]["value"] * 2
o["dsv3_kib"] = rd(dsv3 / 1024, 1)
o["h200_ridge"] = rd(P["h200_sxm_bf16_dense"]["value"] / P["h200_sxm_memory_bandwidth"]["value"], 0)
o["h200_7b_floor"] = rd(nv("model.7B.multiplied_gb") / P["h200_sxm_memory_bandwidth"]["value"], 2)
# --- the toy (this page's run, median of 3 repeats)
pp = {int(k): v for k, v in TOY["per_position"].items()}
o["toy"] = {k: [rd(v["no_cache_ms"], 2), rd(v["kv_ms"], 2)] for k, v in sorted(pp.items())}
wa = TOY["whole_answer"]
o["toy_whole_nc_s"] = rd(wa["no_cache"]["total_ms"] / 1e3, 2)
o["toy_whole_kv_s"] = rd(wa["kv"]["total_ms"] / 1e3, 2)
o["toy_whole_ratio"] = rd(wa["no_cache"]["total_ms"] / wa["kv"]["total_ms"], 2)
o["toy_identical_bf16"] = wa["identical_prefix_bf16"]
o["passes_nocache"] = sum(512 + t for t in range(256))                        # 163,712 positions
o["passes_cache"] = 512 + 255
o["passes_ratio"] = rd(o["passes_nocache"] / o["passes_cache"], 0)
o["toy_05_floor"] = rd(nv("model.0.5B.floor_ms"), 2)
if PARTS:
    pr = PARTS["by_n"]
    o["parts"] = {int(k): {kk: rd(vv, 2) for kk, vv in v.items()} for k, v in pr.items()}
o["toy_test_f32"] = nv("toy.test_pass_float32")
o["toy_bf16_world"] = nv("toy.bf16_identical.ii_kv_cache")
# --- around the prefill at 512 tokens: client TTFT minus prefill, in this sweep and in lesson 0's run
o["around512_sweep"] = rd(pf[512]["ttft_ms"] - pf[512]["prefill_ms"], 2)
o["around512_l0"] = rd(nv("vllm.one.ttft_ms.median") - pre512, 2)
# --- 64 users (world vllm_sweep: 512 in, 256 out, closed loop), vLLM's 2,048-token step budget (max_num_batched_tokens, its default here)
BUDGET = 2048
o["budget_prompt_tokens"] = BUDGET - 64                                       # 1,984 beside the 64 decodes
o["budget_prompts"] = rd((BUDGET - 64) / 512, 1)                              # about four 512-token prompts
o["prompt_tokens_per_step"] = rd(64 * 512 / 256, 0)                          # 64 answer tokens a step, 512 prompt tokens per 256
o["steps_per_budget_step"] = rd((BUDGET - 64) / (64 * 512 / 256), 1)          # about one step in 15.5
o["c64_long_share_pct"] = rd((nv("vllm.sweep.c64.tpot_ms.median") - nv("vllm.sweep.c64.itl_ms.median"))
                             / (nv("vllm.sweep.c64.itl_ms.p99") - nv("vllm.sweep.c64.itl_ms.median")) * 100, 0)
o["pf8192_per_piece"] = rd(pf[8192]["prefill_ms"] / 4, 0)                    # 8,192 tokens in 4 pieces of 2,048
# lesson 3's own run (published on lesson 3, Batching: its step table): 9.71 ms at 1 request, 11.24 ms at 64, context averaging 288 tokens
# (32 of prompt plus half of 512); this sweep's 640 (512 plus half of 256)
L3_STEP1, L3_STEP64 = 9.71, 11.24
o["l3_step_growth_pct"] = rd((L3_STEP64 / L3_STEP1 - 1) * 100, 0)
o["ctx_extra_ms"] = rd(64 * ((512 + 256 / 2) - (32 + 512 / 2)) * o["kv_b"] / (BW * GB) * 1e3, 1)
# lesson 0's static batch through plain generate() (published on lesson 0, section 8): 7.77 s for 64 requests, 3.10 s for one
o["l0_static_ratio"] = rd(7.77 / 3.10, 1)
# --- section 3: the rule's ratio below the crossing, largest at 96 to 160 tokens
# answer token (lesson 0's 9.728 ms) against this sweep's prefill per prompt token, by prompt length
o["cost_ratio"] = {k: rd(nv("vllm.one.tpot_ms.median") / (pf[k]["prefill_ms"] / k), 0) for k in sorted(pf)}
o["mix_avg16"] = rd((15 * nv("vllm.sweep.c64.itl_ms.median") + nv("vllm.sweep.c64.itl_ms.p99")) / 16, 1)   # the figure: 15 decode-only gaps and one mixed
o["pf_ratio"] = {k: rd(pf[k]["prefill_ms"] / max(nv("model.7B.floor_ms"), k * gflop_pre / PEAK), 2) for k in sorted(pf)}

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump(o, open(os.path.join(SRC, "out", "l1.json"), "w"), indent=1, sort_keys=True)
fig = {"prefill": [[k, o["pf"][k], o["pf_rule"][k], o["pf_ttft"][k], o["pf_rate"][k]] for k in sorted(o["pf"])],
       "context": [[k, o["cx"][k], rd(k * o["kv_b"] / GB, 2), rd((mult * 2 + k * o["kv_b"]) / (BW * GB) * 1e3, 2), o["cx_meas_rise"][k], o["cx_rule_rise"][k]] for k in sorted(o["cx"])],
       "cross": o["cross_prompt"], "ms_tok": o["ms_per_prompt_token_arith"], "tpot_c128": o["cx"][128], "mha_gib": o["mha_u64x4096_gib"], "u64_gib": o["u64x4096_gib"],
       "toy": [[k] + o["toy"][k] for k in sorted(o["toy"])],
       "floor": o["floor_ms"], "kv_b": o["kv_b"], "kv_tokens": o["kv_tokens"], "weights_gib": o["weights_gib"],
       "kv_gib": o["kv_gib"], "other_gib": o["other_gib"], "card_gib": o["card_gib"], "budget_gib": o["budget_gib"],
       "mix": {"dec": o["c64_itl_med"], "mixed": o["c64_itl_p99"], "tpot": o["c64_tpot_med"], "budget_prompt": o["budget_prompt_tokens"]},
       "one": {"front": rd(nv("vllm.one.ttft_ms.median") - pre512 - nv("vllm.one.phase.request_queue_time_seconds_mean_ms"), 2),
               "queue": o["queue_ms"], "prefill": o["prefill512"], "tpot": o["tpot"], "steps": 255}}
with open(os.path.join(SRC, "parts", "22_js_pd_data.js"), "w") as f:
    f.write("// written by src/code/l1_numbers.py from the world's numbers.json and this page's runs; do not edit by hand\n")
    f.write("window.PD=" + json.dumps(fig, separators=(",", ":")) + ";\n")
print(json.dumps({k: v for k, v in o.items() if not isinstance(v, dict)}, indent=0))
