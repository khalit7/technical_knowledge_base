"""q8_numbers.py: every number lesson 8's Reading tab prints, from this page's runs (src/runs/) and the course world's
numbers.json and published.json. Writes out/l8.json ({"fill": {key: text as printed}}) and parts/22_js_q8_data.js
(window.L8, for the figures). build.sh replaces each @@key@@ in the page with fill[key]; an unknown key stops the build.
usage: python3 src/code/q8_numbers.py
"""
import re
import json, os, sys
from html import escape as esc
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
RUNS = os.path.join(SRC, "runs")
WD = os.path.join(SRC, "..", "..", "src", "world")
W = json.load(open(os.path.join(WD, "numbers.json")))
PUB = json.load(open(os.path.join(WD, "published.json")))


def f(v, d=0):                                     # half-up, thousands separated, as the page prints
    q = Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{q:,.{d}f}"


def wv(k):
    return W[k]["value"]


def pv(k):
    return PUB[k]["value"]


def load(name):
    p = os.path.join(RUNS, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else None


def med(run, c, key="tpot_ms.median"):
    """median over the 3 repeats of a sweep level (the harness's combine)"""
    return run["sweep"][str(c)]["combined"][key]["median"]


fill, data = {}, {}
C_AWQ, C_FP8, C_KV = "var(--c3)", "var(--c2)", "var(--c6)"
B = load("q8_bytes")
GB = 1e9
BW = wv("bench.bandwidth_gbps") if "bench.bandwidth_gbps" in W else B["bandwidth_bytes_s"] / GB
fill["bw"] = f(BW)

# ---- section 1: bytes per step
b16, b8, b4 = B["bf16"], B["fp8"], B["awq"]
fill["lin_weights"] = f(b16["linear_weights"] / 1e9, 2) + " billion"
fill["out_gb"] = f(b16["output_layer_bytes"] / GB, 2)
fill["input_gb"] = f(b16["input_table_bytes"] / GB, 2)
fill["other_mb"] = f(b16["other_bytes"] / 1e6, 2)
fill["lin_bf16_gb"] = f(b16["linear_weights"] * 2 / GB, 2)
fill["lin_fp8_gb"] = f(b8["linear_bytes"] / GB, 2)
fill["w_bf16_gb"] = f(b16["read_gb"], 2)
fill["w_fp8_gb"] = f(b8["read_gb"], 2)
fill["w_awq_gb"] = f(b4["read_gb"], 2)
fill["floor_bf16"] = f(b16["floor_ms"], 2)
fill["floor_fp8"] = f(b8["floor_ms"], 2)
fill["floor_awq"] = f(b4["floor_ms"], 2)
fill["awq_codes_gb"] = f(b4["codes_bytes"] / GB, 2)
fill["awq_scales_gb"] = f(b4["scales_bytes"] / GB, 2)
fill["awq_zeros_gb"] = f(b4["zeros_bytes"] / GB, 3)
fill["awq_bits"] = f(b4["bits_per_linear_weight"], 2)
fill["ratio_awq_bytes"] = f(b16["read_gb"] / b4["read_gb"], 2)
fill["ratio_fp8_bytes"] = f(b16["read_gb"] / b8["read_gb"], 2)
q4 = B["gguf_Q4_K_M"]
fill["q4km_gb"] = f(q4["read_gb"], 2)
fill["q4km_floor"] = f(q4["floor_ms"], 2)
fill["l70_weights"] = f(pv("llama31_70b_multiplied_weights_per_decode_token_calc") / 1e9, 1)
fill["l70_fp8_gb"] = f(pv("llama31_70b_fp8_bf16head_decode_bytes_calc"), 1)
fill["l70_floor_x1"] = f(pv("llama31_70b_fp8_bf16head_floor_h200_x1_calc"), 1)
fill["l70_floor_x8"] = f(pv("llama31_70b_fp8_bf16head_floor_h200_x8_calc"), 2)
data["bytes"] = {"bw": BW, "rows": [
    {"label": "bf16", "floor": b16["floor_ms"], "parts": [
        {"gb": b16["linear_weights"] * 2 / GB, "c": "var(--c1)"}, {"gb": b16["output_layer_bytes"] / GB, "c": "var(--c4)"}]},
    {"label": "fp8", "floor": b8["floor_ms"], "parts": [
        {"gb": b8["linear_bytes"] / GB, "c": "var(--c1)"}, {"gb": b8["output_layer_bytes"] / GB, "c": "var(--c4)"}]},
    {"label": "4-bit AWQ", "floor": b4["floor_ms"], "parts": [
        {"gb": b4["codes_bytes"] / GB, "c": "var(--c1)"}, {"gb": (b4["scales_bytes"] + b4["zeros_bytes"]) / GB, "c": "var(--c5)"},
        {"gb": b4["output_layer_bytes"] / GB, "c": "var(--c4)"}]}]}
G = load("q8_group")
data["group"] = {"w": G["w"], "q": G["q"], "scale": G["scale"], "zero": G["zero"], "back0": G["back"][0]}
fill["grp_err"] = f(100 * G["mean_abs_error"] / G["mean_abs_weight"])

# ---- the desk's bf16 reference (one canonical value per quantity)
c1_bf16, c256_bf16 = wv("vllm.sweep.c1.tpot_ms.median"), wv("vllm.sweep.c256.out_tok_s")
fill["c1_bf16"] = f(c1_bf16, 2)
fill["c256_bf16"] = f(c256_bf16)
fill["kv_bf16"] = f(wv("vllm.sweep.server.kv_tokens"))

R = {k: load("q8_" + k) for k in ("bf16", "fp8", "awq", "awq_triton", "bf16_fi", "kvfp8_fi", "fp8_kvfp8", "nvfp4", "kvfp8_fa2", "bf16_sw", "fp8_fi", "kvfp8_e5m2", "kvfp8_skip", "kvfp8_pth")}
rows = [{"k": "bf16", "label": "bf16", "c1": c1_bf16, "c256": c256_bf16}]
for k, lab, ck in (("fp8", "fp8 weights", "fp8"), ("awq", "4-bit (AWQ)", "awq"), ("awq_triton", "4-bit, other kernel", "awqt")):
    r = R[k]
    if r and "sweep" in r:
        rows.append({"k": ck, "label": lab, "c1": med(r, 1), "c256": med(r, 256, "out_tok_s") if "256" in r["sweep"] else None})
        fill["c1_" + ck] = f(med(r, 1), 2)
        if "256" in r["sweep"]:
            fill["c256_" + ck] = f(med(r, 256, "out_tok_s"))
data["puzzle"] = {"rows": rows}


def have(*names):
    return all(R.get(n) for n in names)


def lng(r, key):                                   # the long run's combined median
    return r["long"]["combined"][key]["median"]


def lmax(r, key, where="gauges"):
    return max(x[where].get(key) or 0 for x in r["long"]["repeats"])


LOG = (load("q8_logs") or {}).get("configs", {})
HW = json.load(open(os.path.join(SRC, "..", "..", "..", "topic_hardware", "src", "world", "numbers.json")))
roof16, roof8 = HW["matmul"]["bf16"]["8192"]["value"], HW["matmul"]["fp8"]["8192"]["value"]
HWP = json.load(open(os.path.join(SRC, "..", "..", "..", "topic_hardware", "src", "world", "published.json")))
_ds = HWP["bench_datasheet"]["peak_dense_tflops"]
_pc = HW["fp8"]["sustained_per_clock"]
fill["ds_fp8"], fill["ds_bf16"] = f(_ds["fp8_tensor_fp32_accumulate"]), f(_ds["bf16_tensor_fp32_accumulate"], 1)
fill["fp8_per_clock"] = f(_pc["fp8"]["random_4s"]["multiply_adds_per_sm_per_clock"] / (_pc["fp8"]["row_multiply_adds_per_sm_per_clock"] * _ds["fp8_tensor_fp32_accumulate"] / _pc["fp8"]["row_tflops_at_2407"]), 2)
fill["fp8_per_clock_mm"] = f(HW["matmul"]["fp8"]["8192"]["fraction_of_peak_at_clock"], 2)
fill["roof_bf16"], fill["roof_fp8"], fill["roof_ratio"] = f(roof16, 1), f(roof8, 1), f(roof8 / roof16, 2)
fill["h200_fp8"], fill["h200_bf16"], fill["h200_mem"] = f(pv("h200_sxm_fp8_dense")), f(pv("h200_sxm_bf16_dense"), 1), f(pv("h200_sxm_memory"))
kvb = wv("model.7B.kv_bytes_per_token")
fill["kvb_bf16"], fill["kvb_fp8"] = f(kvb / 1024), f(kvb / 2048)
fill["lin_awq_gb"] = f((b4["codes_bytes"] + b4["scales_bytes"] + b4["zeros_bytes"]) / GB, 2)
if "fp8" in LOG:
    fill["kv_fp8"] = f(LOG["fp8"]["kv_tokens"])

# ---- section 4: the sweep
SW = {"bf16": {c: (wv(f"vllm.sweep.c{c}.out_tok_s"), wv(f"vllm.sweep.c{c}.tpot_ms.median")) for c in (1, 16, 64, 256)}}
for k in ("fp8", "awq", "awq_triton"):
    if R.get(k) and "sweep" in R[k]:
        SW[k] = {c: (med(R[k], c, "out_tok_s"), med(R[k], c)) for c in (1, 16, 64, 256) if str(c) in R[k]["sweep"]}
fill["sweep_rows"] = "".join("<tr><td>" + str(c) + "</td>" + "".join(
    "<td>" + (f(SW[k][c][0]) if k in SW and c in SW[k] else "") + "</td>" for k in ("bf16", "fp8", "awq", "awq_triton")) + "</tr>"
    for c in (1, 16, 64, 256))
for k, ck in (("bf16", "bf16"), ("fp8", "fp8"), ("awq", "awq")):
    if k in SW:
        fill["c16_" + ck], fill["c64_" + ck] = f(SW[k][16][0]), f(SW[k][64][0])
if "fp8" in SW and "awq" in SW:
    fill["spd256_fp8"] = f(SW["fp8"][256][0] / c256_bf16, 2)
    fill["spd256_awq"] = f(SW["awq"][256][0] / c256_bf16, 2)
    fill["pct256_awq"] = f(100 * abs(SW["awq"][256][0] / c256_bf16 - 1))
    fill["spd256_fp8_awq"] = f(SW["fp8"][256][0] / SW["awq"][256][0], 2)
    fill["tpot256_bf16"], fill["tpot256_fp8"] = f(SW["bf16"][256][1], 1), f(SW["fp8"][256][1], 1)
    fill["spd_fp8"] = f(c1_bf16 / SW["fp8"][1][1], 2)
    fill["fp8_vs_awq_bytes"] = f(b8["read_gb"] / b4["read_gb"], 1)
    fill["spd_awq"] = f(c1_bf16 / SW["awq"][1][1], 2)
if "awq_triton" in SW:
    fill["slow_awqt"] = f(SW["awq_triton"][1][1] / c1_bf16, 2)
    fill["c256_awqt"] = f(SW["awq_triton"][256][0])
names = {"bf16": "bf16", "fp8": "fp8 weights (W8A8)", "awq": "4-bit, Marlin", "awq_triton": "4-bit, Triton"}
ck = {"bf16": "bf16", "fp8": "fp8", "awq": "awq", "awq_triton": "awqt"}
data["sweep"] = {"bf16_256": c256_bf16, "series": [{"name": names[k], "k": ck[k], "points": [[c, SW[k][c][0]] for c in sorted(SW[k])]} for k in SW]}
CTRL = R.get("bf16_sw")
if CTRL and "sweep" in CTRL:
    d1 = 100 * (round(med(CTRL, 1), 2) / round(c1_bf16, 2) - 1)
    d256 = 100 * (round(med(CTRL, 256, "out_tok_s")) / round(c256_bf16) - 1)   # from the printed numbers
    fill["bf16_ctrl_note"] = (f"rerun in this session as a control: {f(med(CTRL, 1), 2)} ms at one user and "
                              f"{f(med(CTRL, 256, 'out_tok_s'))} tokens a second at 256, within {f(max(abs(d1), abs(d256)), 2)}%")

# ---- section 5: the fp8 cache
NEED = 64 * (4096 + 256)
fill["kv_need"] = f(NEED)
if have("bf16_fi", "kvfp8_fi"):
    A, Bk = R["bf16_fi"], R["kvfp8_fi"]
    ka, kb = LOG["bf16_fi"]["kv_tokens"], LOG["kvfp8_fi"]["kv_tokens"]
    fill["kv_fi_bf16"], fill["kv_fi_fp8"], fill["kv_room_ratio"] = f(ka), f(kb), f(kb / ka, 2)
    fill["kv_run_bf16"], fill["kv_run_fp8"] = f(lmax(A, "running_max")), f(lmax(Bk, "running_max"))
    fill["kv_pre_bf16"], fill["kv_pre_fp8"] = f(lmax(A, "preemptions", "metrics")), f(lmax(Bk, "preemptions", "metrics"))
    fill["kv_ttft_bf16"], fill["kv_ttft_fp8"] = f(lng(A, "ttft_ms.median") / 1000, 1), f(lng(Bk, "ttft_ms.median") / 1000, 1)
    fill["kv_ttft_max_fp8"] = f(sorted(x["summary"]["ttft_ms"]["max"] for x in Bk["long"]["repeats"])[1] / 1000, 1)   # median of the 3 repeats
    fill["kv_ttft99_bf16"], fill["kv_ttft99_fp8"] = f(lng(A, "ttft_ms.p99") / 1000, 1), f(lng(Bk, "ttft_ms.p99") / 1000, 1)
    fill["kv_wait_bf16"] = f(sorted(x["gauges"]["waiting_median"] for x in A["long"]["repeats"])[1])
    fill["kv_tps_bf16"], fill["kv_tps_fp8"] = f(lng(A, "out_tok_s")), f(lng(Bk, "out_tok_s"))
    fill["kv_gain"] = f(lng(Bk, "out_tok_s") / lng(A, "out_tok_s"), 2)
    fill["kv_tps_fa2"] = f(lng(R["bf16"], "out_tok_s"))
    fill["kv_gain_fa2"] = f(lng(Bk, "out_tok_s") / lng(R["bf16"], "out_tok_s"), 2)
    fill["kv_req_ratio"] = f(lmax(Bk, "running_max") / lmax(A, "running_max"), 2)
    fill["kv_tpot_bf16"], fill["kv_tpot_fp8"] = f(lng(A, "tpot_ms.median"), 1), f(lng(Bk, "tpot_ms.median"), 1)
    fill["kv_l4_count"] = f((LOG["bf16_fi"]["kv_tokens"] // 64 - 1) // (4352 // 64))   # lesson 4: 64-token blocks, one kept back
    fill["kv_chk_users"], fill["kv_chk_users_bf16"] = f(kb // 8448), f(ka // 8448)
    a1, b1 = med(A, 1), med(Bk, 1)
    a256, b256 = med(A, 256, "out_tok_s"), med(Bk, 256, "out_tok_s")
    fill["kv_c1_kv8"], fill["kv_c1_kv16"] = f(b1, 2), f(a1, 2)
    fill["kv_runmed_bf16"], fill["kv_runmed_fp8"] = f(sorted(x["gauges"]["running_median"] for x in A["long"]["repeats"])[1]), f(sorted(x["gauges"]["running_median"] for x in Bk["long"]["repeats"])[1])
    fill["kv_short_note"] = (f"With the short requests of section 4 (512 prompt tokens), the fp8 cache changes little: {f(b1, 2)} against "
                             f"{f(a1, 2)} ms at one user, {f(b256)} against {f(a256)} tokens a second at 256 users, both on FlashInfer.")
    fill["kv_short_wrong"] = (f"at 256 users with 512-token prompts the fp8 cache makes {f(b256)} tokens a second against the bf16 cache's "
                              f"{f(a256)}, and at one user its step is {f(b1, 2)} ms against {f(a1, 2)}.")
    rows = [{"label": "bf16 weights, bf16 cache", "k": "bf16", "kv": ka, "run": lmax(A, "running_max"), "tps": lng(A, "out_tok_s")},
            {"label": "bf16 weights, fp8 cache", "k": "kv8", "kv": kb, "run": lmax(Bk, "running_max"), "tps": lng(Bk, "out_tok_s")}]
    if have("fp8_fi", "fp8_kvfp8"):
        Cw, Dw = R["fp8_fi"], R["fp8_kvfp8"]
        fill["kv_tps_w8"], fill["kv_tps_w8kv8"] = f(lng(Cw, "out_tok_s")), f(lng(Dw, "out_tok_s"))
        fill["kv_room_w8"], fill["kv_room_w8kv8"] = f(LOG["fp8_fi"]["kv_tokens"]), f(LOG["fp8_kvfp8"]["kv_tokens"])
        fill["kv_run_w8"] = f(lmax(Cw, "running_max"))
        fill["kv_gain_w8"] = f(lng(Dw, "out_tok_s") / lng(Cw, "out_tok_s"), 2)
        rows += [{"label": "fp8 weights, bf16 cache", "k": "fp8", "kv": LOG["fp8_fi"]["kv_tokens"], "run": lmax(Cw, "running_max"), "tps": lng(Cw, "out_tok_s")},
                 {"label": "fp8 weights, fp8 cache", "k": "kv8", "kv": LOG["fp8_kvfp8"]["kv_tokens"], "run": lmax(Dw, "running_max"), "tps": lng(Dw, "out_tok_s")}]
    data["kv"] = {"need": NEED, "rows": rows}
l70b, l70f = pv("llama31_70b_kv_cache_bytes_per_token_bf16_calc"), pv("llama31_70b_kv_cache_bytes_per_token_fp8_calc")
fill["l70_kv_bf16"], fill["l70_kv_fp8"] = f(l70b / 1024), f(l70f / 1024)
l70_stored = pv("llama31_70b_fp8_bf16head_decode_bytes_calc") + 2 * pv("llama31_70b_input_embedding_params_calc") / 1e9   # + the bf16 input table
fill["l70_stored_gb"] = f(l70_stored, 1)
fill["l70_in_gb"] = f(2 * pv("llama31_70b_input_embedding_params_calc") / 1e9, 1)
fill["l70_bf16_gb"] = f(2 * pv("llama31_70b_total_params_calc") / 1e9, 1)
fill["l70_fp8_all_gb"] = f(pv("llama31_70b_fp8_decode_bytes_calc"), 1)
# NVIDIA's "141GB" per H200 is a rounded label, not decimal bytes: nvidia-smi reports 143,771 MiB per H200
# (github.com/NVIDIA/cuda-samples/issues/311, 2024-12-06, read 2026-12-21), 150.8 GB in bytes
H200_B = 143771 * 2**20 / 1e9
fill["h200_mib"], fill["h200_gb_bytes"] = f(143771), f(H200_B, 1)
fill["l70_lay_bf16_gb"] = f(2 * pv("llama31_70b_multiplied_weights_per_decode_token_calc") / 1e9)
left = 8 * H200_B - l70_stored
fill["l70_left_gb"] = f(left)
fill["l70_kv_tok_bf16"], fill["l70_kv_tok_fp8"] = f(left * 1e9 / l70b / 1e6, 1), f(left * 1e9 / l70f / 1e6, 1)

# ---- section 6: quality
Q = (load("q8_quality") or {}).get("vs_reference", {})
ref_eval = R["bf16"]["eval"]
fill["edit_before"] = f(ref_eval["edit_prompt_diff_per_100_words"], 2)
fill["q_edit_ref_ops"] = f(ref_eval["edit_diff_per_100_words"], 2)
fill["q_edit_rep_ops"] = f(R["bf16"]["eval2"]["edit_diff_per_100_words"], 2)
fill["q_edit_rep"] = f(Q["bf16_eval2"]["edit_same"])
fill["q_ar_ref"] = f(ref_eval["arith_right"])
fill["noise_ppl"] = f(abs(Q["bf16_fi"]["ppl_change_pct"]), 3)
qn = {"bf16_fi": "fi", "fp8": "fp8", "awq": "awq"}
for k, n in qn.items():
    fill[f"q_flip_{n}"] = f(Q[k]["top1_differ_n"])
    fill[f"q_flip_{n}_pct"] = f(100 * Q[k]["top1_differ_n"] / 90024, 1)
    fill[f"q_ppl_{n}"] = f(Q[k]["ppl_change_pct"], 3 if n == "fi" else 2)
fill["q_flip_fp8_x"] = f(Q["fp8"]["top1_differ_n"] / Q["bf16_fi"]["top1_differ_n"], 1)
fill["q_ppl_awq_abs"], fill["q_ppl_awqt_abs"] = f(Q["awq"]["ppl"], 3), f(Q["awq_triton"]["ppl"], 3)
fill["q_ar_fp8"], fill["q_ar_awq"] = f(Q["fp8"]["arith_right"]), f(Q["awq"]["arith_right"])
fill["q_ar_fp8_changed"] = f(300 - Q["fp8"]["arith_same"])
fill["q_ar_awq_lost"], fill["q_ar_awq_won"] = f(Q["awq"]["arith_only_ref_right"]), f(Q["awq"]["arith_only_this_right"])
fill["q_ar_awq_p"] = f(Q["awq"]["arith_mcnemar_p"], 3)
fill["q_edit_fp8"], fill["q_edit_awq"] = f(R["fp8"]["eval"]["edit_diff_per_100_words"], 2), f(R["awq"]["eval"]["edit_diff_per_100_words"], 2)
for _k, _n in (("fp8", "fp8"), ("awq", "awq")):
    fill[f"q_ed_{_n}_c"], fill[f"q_ed_{_n}_f"] = f(Q[_k]["edit_closer"]), f(Q[_k]["edit_further"])
    fill[f"q_ed_{_n}_p"] = f(Q[_k]["edit_sign_p"], 2)
qrows = [("bf16 (reference)", R["bf16"]["ppl"]["ppl"], "", ref_eval, "bf16")]
qrows.append(("bf16, second run", None, "", R["bf16"]["eval2"], None))
qrows.append(("bf16, FlashInfer attention", Q["bf16_fi"]["ppl"], Q["bf16_fi"]["top1_differ_n"], R["bf16_fi"]["eval"], "bf16"))
qrows.append(("fp8 weights", Q["fp8"]["ppl"], Q["fp8"]["top1_differ_n"], R["fp8"]["eval"], "fp8"))
qrows.append(("4-bit AWQ, Marlin", Q["awq"]["ppl"], Q["awq"]["top1_differ_n"], R["awq"]["eval"], "awq"))
qrows.append(("4-bit AWQ, Triton", Q["awq_triton"]["ppl"], Q["awq_triton"]["top1_differ_n"], None, "awqt"))
if "kvfp8_fi" in Q and Q["kvfp8_fi"]:
    qrows.append(("fp8 cache, bf16 weights (against bf16 on FlashInfer)", Q["kvfp8_fi"]["ppl"], Q["kvfp8_fi_vs_bf16_fi"]["top1_differ_n"], R["kvfp8_fi"]["eval"], "kv8"))
if "kvfp8_skip_vs_bf16_fi" in Q:
    qrows.append(("fp8 cache, layers 0 and 27 in bf16 (against bf16 on FlashInfer)", Q["kvfp8_skip_vs_bf16_fi"]["ppl"], Q["kvfp8_skip_vs_bf16_fi"]["top1_differ_n"], R["kvfp8_skip"]["eval"], "kv8"))
fill["q_ppl_kern"] = f(100 * (Q["awq_triton"]["ppl"] / Q["awq"]["ppl"] - 1), 3)
fill["q_npos"] = f(load("q8_quality")["positions"])
fill["q_rows"] = "".join(
    f"<tr><td>{n}</td><td>{f(p, 3) if p else 'not rerun'}</td><td>{(f(t) + ' (' + f(100 * t / 90024, 1) + '%)') if t != '' else ''}</td>"
    f"<td>{f(e['edit_diff_per_100_words'], 2) if e else ''}</td><td>{f(e['arith_right']) if e else ''}</td></tr>"
    for n, p, t, e, _ in qrows)
data["qual"] = {"n": load("q8_quality")["positions"], "rows": [{"label": n.replace(" (reference)", ""), "ppl": p, "flip": (t if t != "" else None), "k": k}
                         for n, p, t, e, k in qrows if p and k != "kv8"]}
if "kvfp8_fi_vs_bf16_fi" in Q:
    kq = Q["kvfp8_fi_vs_bf16_fi"]
    fill["q_kv_line"] = (f"perplexity {('+' if kq['ppl_change_pct'] >= 0 else '')}{f(kq['ppl_change_pct'], 2 if abs(kq['ppl_change_pct']) < 100 else 0)}%, {f(kq['top1_differ_n'])} top-1 tokens "
                         f"differ ({f(100 * kq['top1_differ_n'] / 90024, 1)}%), {f(kq['arith_right'])} multiplications right against "
                         f"{f(R['bf16_fi']['eval']['arith_right'])}, edit score {f(R['kvfp8_fi']['eval']['edit_diff_per_100_words'], 2)} against "
                         f"{f(R['bf16_fi']['eval']['edit_diff_per_100_words'], 2)}.")
    fill["adv_qual_fi_note"] = (f"against bf16 on FlashInfer: perplexity {f(kq['ppl_change_pct'], 2)}%, {f(kq['top1_differ_n'])} top-1 tokens differ, "
                                f"{f(kq['edit_same'])} of 160 edit answers and {f(kq['arith_same'])} of 300 arithmetic answers identical")


# ---- Advanced: every run
CFG = [("bf16", "bf16", "bf16", "FlashAttention 2"), ("bf16_sw", "bf16", "bf16", "FlashAttention 2"),
       ("fp8", "fp8 e4m3, per matrix (online)", "bf16", "FlashAttention 2"),
       ("awq", "int4 AWQ, group 128 (Qwen's file, fp16)", "fp16", "FlashAttention 2"),
       ("awq_triton", "int4 AWQ, group 128 (same file)", "fp16", "FlashAttention 2"),
       ("bf16_fi", "bf16", "bf16", "FlashInfer"), ("kvfp8_fi", "bf16", "fp8 e4m3, scale 1.0", "FlashInfer"),
       ("fp8_fi", "fp8 e4m3, per matrix (online)", "bf16", "FlashInfer"),
       ("fp8_kvfp8", "fp8 e4m3, per matrix (online)", "fp8 e4m3, scale 1.0", "FlashInfer"),
       ("kvfp8_fa2", "bf16", "fp8 e4m3", "FlashAttention 2"), ("nvfp4", "asked for NVFP4 (<code>nvfp4_per_token</code>): 0 layers quantized, so bf16", "bf16", "FlashAttention 2"),
       ("kvfp8_skip", "bf16", "fp8 e4m3, scale 1.0; layers 0 and 27 bf16", "FlashInfer"),
       ("kvfp8_e5m2", "bf16", "fp8 e5m2", "FlashInfer"), ("kvfp8_pth", "bf16", "fp8 e4m3, a scale per token and head", "FlashInfer")]


def kern(c):
    ks = [x for x in LOG.get(c, {}).get("kernels", []) if x["layer"] == "linear" and x["count"] >= 100]
    return ks[0]["backend"] if ks else ("unquantized bf16 (cuBLAS)" if LOG.get(c, {}).get("kernels") else "")


rows = []
for c, w, kv, att in CFG:
    if c not in LOG and not R.get(c):
        continue
    L = LOG.get(c, {})
    if L.get("error"):
        rows.append(f"<tr><td><code>{c}</code></td><td>{w}</td><td>{kv}</td><td>{att}</td><td colspan=\"3\">refused to start: {esc(L['error'][:260])}</td></tr>")
        continue
    if R.get(c) and not (R[c].get("start") or {}).get("started", True):
        rows.append(f"<tr><td><code>{c}</code></td><td>{w}</td><td>{kv}</td><td>{att}</td><td colspan=\"3\">crashed while starting (after loading the "
                    f"weights): <q>CUDA error: an illegal memory access was encountered</q></td></tr>")
        assert any("illegal memory access" in x for x in R[c]["start"]["errors"])
        continue
    rows.append(f"<tr><td><code>{c}</code></td><td>{w}</td><td>{kv}</td><td>{att}</td><td>{kern(c)}</td><td>{f(L['weights_gib'], 2) if 'weights_gib' in L else ''}</td><td>{f(L['kv_tokens']) if 'kv_tokens' in L else ''}</td></tr>")
fill["adv_cfg_rows"] = "".join(rows)
rows = []
for c, *_ in CFG:
    r = R.get(c)
    if not r or "sweep" not in r:
        continue
    cells = []
    for u in (1, 16, 64, 256):
        if str(u) not in r["sweep"]:
            cells.append("<td></td>")
            continue
        cb = r["sweep"][str(u)]["combined"]
        sp = max(cb["out_tok_s"]["spread"], cb["tpot_ms.median"]["spread"])
        cells.append(f"<td>{f(cb['out_tok_s']['median'])} / {f(cb['tpot_ms.median']['median'], 2)}{' (spread ' + f(100 * sp, 1) + '%)' if sp >= 0.01 else ''}</td>")
    rows.append(f"<tr><td><code>{c}</code></td>" + "".join(cells) + "</tr>")
rows.insert(0, "<tr><td>bf16 (course desk, <code>numbers.json</code>)</td>" + "".join(
    f"<td>{f(SW['bf16'][u][0])} / {f(SW['bf16'][u][1], 2)}</td>" for u in (1, 16, 64, 256)) + "</tr>")
fill["adv_sweep_rows"] = "".join(rows)
fill["adv_ctrl_note"] = ("The Reading tab's bf16 numbers are the course desk's (the first row), as in lesson 3; "
                         + (fill["bf16_ctrl_note"] + "." if "bf16_ctrl_note" in fill else "the control rerun is pending."))
rows = []
for c, *_ in CFG:
    r = R.get(c)
    if not r or "long" not in r:
        continue
    rows.append(f"<tr><td><code>{c}</code></td><td>{f(lng(r, 'out_tok_s'))}</td><td>{f(lng(r, 'ttft_ms.median'))}</td><td>{f(lng(r, 'ttft_ms.p99'))}</td>"
                f"<td>{f(lng(r, 'tpot_ms.median'), 1)}</td><td>{f(lmax(r, 'running_max'))}</td><td>{f(lmax(r, 'preemptions', 'metrics'))}</td></tr>")
fill["adv_long_rows"] = "".join(rows)
rows = []
for c, *_ in CFG:
    r = R.get(c)
    if not r or "ppl" not in r:
        continue
    q = Q.get(c, {})
    for key in ("eval", "eval2"):
        e = r.get(key)
        if key == "eval2" and not e:
            continue
        lab = c + (" (second run)" if key == "eval2" else "")
        qq = Q.get("bf16_eval2", {}) if key == "eval2" else q
        rows.append(f"<tr><td><code>{lab}</code></td><td>{f(r['ppl']['ppl'], 3) if key == 'eval' else ''}</td>"
                    f"<td>{(f(q['top1_differ_n']) + ' (' + f(100 * q['top1_differ_n'] / 90024, 2) + '%)') if 'top1_differ_n' in q and key == 'eval' else ''}</td>"
                    f"<td>{f(e['edit_diff_per_100_words'], 2) if e else ''}</td><td>{(f(qq['edit_same']) + ' of 160') if e and 'edit_same' in qq else ''}</td>"
                    f"<td>{f(e['arith_right']) if e else ''}</td><td>{(f(qq['arith_same']) + ' of 300') if e and 'arith_same' in qq else ''}</td></tr>")
fill["adv_qual_rows"] = "".join(rows)
fill.setdefault("adv_qual_fi_note", "pending")


def gbf(x):
    return f(x / GB, 3)


fill["adv_bytes_rows"] = "".join([
    f"<tr><td>bf16</td><td>Qwen/Qwen2.5-7B-Instruct</td><td>{gbf(b16['linear_weights'] * 2)}</td><td></td><td>{gbf(b16['output_layer_bytes'])}</td><td>{gbf(b16['other_bytes'])}</td><td>{f(b16['read_gb'], 3)}</td><td>{f(b16['floor_ms'], 2)}</td></tr>",
    f"<tr><td>fp8</td><td>made by vLLM at start-up</td><td>{gbf(b8['linear_bytes'])}</td><td>{f(b8['scales_bytes'])} bytes</td><td>{gbf(b8['output_layer_bytes'])}</td><td>{gbf(b8['other_bytes'])}</td><td>{f(b8['read_gb'], 3)}</td><td>{f(b8['floor_ms'], 2)}</td></tr>",
    f"<tr><td>4-bit AWQ</td><td>Qwen/Qwen2.5-7B-Instruct-AWQ</td><td>{gbf(b4['codes_bytes'])}</td><td>{gbf(b4['scales_bytes'] + b4['zeros_bytes'])}</td><td>{gbf(b4['output_layer_bytes'])}</td><td>{gbf(b4['other_bytes'])}</td><td>{f(b4['read_gb'], 3)}</td><td>{f(b4['floor_ms'], 2)}</td></tr>"]
    + [f"<tr><td>GGUF {n}</td><td>{n} file (llama.cpp)</td><td colspan=\"2\">{gbf(B['gguf_' + n]['read_bytes'] - B['gguf_' + n]['output_layer_bytes'])} (codes and scales together)</td><td>{gbf(B['gguf_' + n]['output_layer_bytes'])}</td><td>in the first</td><td>{f(B['gguf_' + n]['read_gb'], 3)}</td><td>{f(B['gguf_' + n]['floor_ms'], 2)}</td></tr>"
       for n in ("bf16", "Q8_0", "Q4_K_M")])
if "awq" in LOG:
    fill["log_marlin_line"] = esc(next(f"{x['layer']:<10}| {x['count']:>5} | {x['backend']:<20}| {x['modules']}" for x in LOG["awq"]["kernels"] if x["count"] == 112))
    fill["adv_log_awq"] = esc("\n".join(f"{x['layer']:<10}| {x['count']:>5} | {x['backend']:<26}| {x['modules']}" for x in LOG["awq"]["kernels"]))


# ---- sections 2 and 3: the profiles
P = (load("q8_prof") or {}).get("runs", {})
STEP_MS = {"bf16": c1_bf16}
for k in ("fp8", "awq", "awq_triton"):
    if k in SW:
        STEP_MS[k] = SW[k][1][1]
LIN_GB = {"bf16": b16["linear_weights"] * 2 / GB, "fp8": b8["linear_bytes"] / GB,
          "awq": (b4["codes_bytes"] + b4["scales_bytes"] + b4["zeros_bytes"]) / GB}
LIN_GB["awq_triton"] = LIN_GB["awq"]
SPLIT = {}
for k in ("bf16", "fp8", "awq", "awq_triton"):
    pr = P.get(k)
    if not pr or "per_matrix" not in pr or not pr["per_matrix"]:
        continue
    ps = pr["per_step_ms"]
    lay = sum(m["ms_median_step"] * 28 for m in pr["per_matrix"].values())
    w16 = ps.get("weights: bf16 or fp16 matmul (cuBLAS)", 0)
    out_l = (w16 - lay) if k == "bf16" else w16
    att = ps.get("attention", 0)
    q = ps.get("activation quantize (fp8), fused with the norm or SiLU", 0)
    busy = pr["busy_ms_per_step"]
    other = busy - lay - out_l - att - q
    SPLIT[k] = {"lay": lay, "out": out_l, "att": att, "q": q, "other": other, "busy": busy, "step": STEP_MS[k],
                "gap": STEP_MS[k] - busy, "gbs": LIN_GB[k] / lay * 1000, "rest": STEP_MS[k] - lay, "steps": pr["decode_steps_used"]}
if SPLIT:
    fill["pf_steps"] = f(min(v["steps"] for v in SPLIT.values()))
    fill["pf_att_bf16"] = f(SPLIT["bf16"]["att"], 2)
    _tk = P["bf16"]["top_kernels_ms_per_step"]
    _ak = lambda s: sum(v for n, v in _tk.items() if s in n)
    fill["pf_att_split"], fill["pf_att_comb"], fill["pf_att_write"] = f(_ak("flash_fwd_splitkv_kernel"), 2), f(_ak("splitkv_combine"), 2), f(_ak("reshape_and_cache"), 2)
    fill["pf_att_read"] = f((512 + 64 // 2) * wv("model.7B.kv_bytes_per_token") / (BW * 1e9) * 1e3, 2)   # the profiled request's mean context
    for k, n in (("bf16", "bf16"), ("fp8", "fp8"), ("awq", "awq"), ("awq_triton", "awqt")):
        if k in SPLIT:
            fill[f"pf_w_{n}"], fill[f"pf_gbs_{n}"], fill[f"pf_rest_{n}"] = f(SPLIT[k]["lay"], 2), f(SPLIT[k]["gbs"]), f(SPLIT[k]["rest"], 2)
    three = [SPLIT[k]["rest"] for k in ("bf16", "fp8", "awq") if k in SPLIT]
    fill["pf_rest_lo"], fill["pf_rest_hi"] = f(min(three), 1), f(max(three), 1)
    if "fp8" in SPLIT:
        fill["pf_q_fp8"] = f(SPLIT["fp8"]["q"], 2)
        _ns = P["bf16"]["per_step_ms"].get("norms", 0) + P["bf16"]["per_step_ms"].get("activation (SiLU)", 0)
        fill["pf_ns_bf16"] = f(_ns, 3)
        fill["pf_q_extra"] = f(SPLIT["fp8"]["q"] - _ns, 2)
        fill["pf_rest_rise"] = f(SPLIT["fp8"]["rest"] - SPLIT["bf16"]["rest"], 2)
    if "awq" in SPLIT:
        A4 = SPLIT["awq"]
        fill["pf_floor_lin_awq"] = f(LIN_GB["awq"] / BW * 1000, 2)
        fill["spd_awq_pf"] = f((SPLIT["bf16"]["lay"] + SPLIT["bf16"]["rest"]) / (A4["lay"] + A4["rest"]), 2)
        fill["two_bit_ms"] = f(A4["lay"] / 2 + A4["rest"], 2)
        fill["two_bit_gain"] = f(A4["step"] / (A4["lay"] / 2 + A4["rest"]), 2)
    if "awq_triton" in SPLIT and "awq" in SPLIT:
        fill["pf_w_ratio"] = f(SPLIT["awq_triton"]["lay"] / SPLIT["awq"]["lay"], 1)
    lab = {"lay": "layer multiplies", "out": "output layer multiply", "att": "attention", "q": "fp8 only: one kernel converting the activations, fused with the norms and SiLU",
           "other": "other kernels (norms and SiLU where not fused, sampling, small copies)", "busy": "kernels' sum", "step": "measured step", "gap": "between kernels"}
    ks3 = [k for k in ("bf16", "fp8", "awq") if k in SPLIT]
    fill["step_rows"] = "".join(f"<tr><td>{lab[r]}</td>" + "".join(f"<td>{'none' if r == 'q' and k != 'fp8' else f(SPLIT[k][r], 2)}</td>" for k in ks3) + "</tr>"
                                for r in ("lay", "out", "att", "q", "other", "busy", "step", "gap"))
    kinds = {"lay": {"n": "layer multiplies", "c": "var(--c1)"}, "out": {"n": "output layer", "c": "var(--c4)"},
             "att": {"n": "attention", "c": "var(--c2)"}, "q": {"n": "fp8 conversion (with norms, SiLU)", "c": "var(--c5)"},
             "other": {"n": "other kernels", "c": "var(--c6)"}, "gap": {"n": "between kernels", "c": "var(--soft)", "dark": 1}}
    flo = {"bf16": b16["floor_ms"], "fp8": b8["floor_ms"], "awq": b4["floor_ms"], "awq_triton": b4["floor_ms"]}
    data["step"] = {"bw": BW, "kinds": kinds, "rows": [
        {"label": {"bf16": "bf16", "fp8": "fp8", "awq": "4-bit, Marlin", "awq_triton": "4-bit, Triton"}[k], "floor": flo[k], "step": SPLIT[k]["step"],
         "parts": [{"k": r, "ms": max(0, SPLIT[k][r])} for r in ("lay", "out", "att", "q", "other", "gap") if SPLIT[k][r] > 0.005]}
        for k in ("bf16", "fp8", "awq", "awq_triton") if k in SPLIT]}
    if "awq" in P and "awq_triton" in P and P["awq"].get("per_matrix") and P["awq_triton"].get("per_matrix"):
        pm, pt = P["awq"]["per_matrix"], P["awq_triton"]["per_matrix"]
        ML = {"qkv_proj": "query, key, value (3,584 \u00d7 4,608)", "o_proj": "attention output (3,584 \u00d7 3,584)",
              "gate_up_proj": "gate and up (3,584 \u00d7 37,888)", "down_proj": "down (18,944 \u00d7 3,584)"}
        data["kern"] = {"bw": BW, "mats": [{"label": ML[m], "marlin": {"gbs": pm[m]["gb_s"], "ms": pm[m]["ms_median_step"]},
                                            "triton": {"gbs": pt[m]["gb_s"], "ms": pt[m]["ms_median_step"]}} for m in ML]}
        fill["pf_marlin_lo"], fill["pf_marlin_hi"] = f(min(x["gb_s"] for x in pm.values())), f(max(x["gb_s"] for x in pm.values()))
        fill["pf_triton_lo"], fill["pf_triton_hi"] = f(min(x["gb_s"] for x in pt.values())), f(max(x["gb_s"] for x in pt.values()))
        fill["pf_triton_o"], fill["pf_triton_down"], fill["pf_triton_gu"] = f(pt["o_proj"]["gb_s"]), f(pt["down_proj"]["gb_s"]), f(pt["gate_up_proj"]["gb_s"])
    rows = []
    for k in ("bf16", "fp8", "awq", "awq_triton"):
        if k not in P or "top_kernels_ms_per_step" not in P[k]:
            continue
        for nm, ms in list(P[k]["top_kernels_ms_per_step"].items())[:6]:
            rows.append(f"<tr><td>{k}</td><td><code>{esc(nm[:70])}</code></td><td>{esc(P[k].get('top_kernels_kind', {}).get(nm, ''))}</td><td>{f(ms, 3)}</td></tr>")
    fill["adv_prof_rows"] = "".join(rows)
    rows = []
    for m in ("qkv_proj", "o_proj", "gate_up_proj", "down_proj"):
        cells = []
        for k in ("bf16", "fp8", "awq", "awq_triton"):
            x = P.get(k, {}).get("per_matrix", {}).get(m)
            cells.append(f"<td>{f(x['ms_median_step'], 3)}, {f(x['gb_s'])}</td>" if x else "<td></td>")
        K_, N_ = {"qkv_proj": (3584, 4608), "o_proj": (3584, 3584), "gate_up_proj": (3584, 37888), "down_proj": (18944, 3584)}[m]
        rows.append(f"<tr><td><code>{m}</code> ({f(K_)} &times; {f(N_)})</td>" + "".join(cells) + "</tr>")
    fill["adv_mat_rows"] = "".join(rows)


# ---- section 5: the key sizes and the repairs
KM = load("q8_kmax")
if KM:
    LY = {x["layer"]: x for x in KM["layers"]}
    fill["km_k27"], fill["km_k0"], fill["km_b27"] = f(LY[27]["k_max"]), f(LY[0]["k_max"]), f(LY[27]["k_bias_max"])
    fill["km_k0b"] = f(LY[0]["k_bias_max"])
    assert all(x["k_over_share"] == 0 and x["v_over_share"] == 0 for x in KM["layers"])
    fill["km_other"] = f(max(x["k_max"] for x in KM["layers"] if x["layer"] not in (0, 27)))
KF = load("q8_kfake")
if KF:
    V = KF["variants"]
    for k, n in (("none", "none"), ("keys_and_values", "kv"), ("keys", "k"), ("values", "v"), ("keys_layers_0_27", "k027"), ("keys_but_0_27", "kbut")):
        fill[f"kf_{n}"] = f(V[k]["ppl"], 2)
    fill["kf_err"], fill["kf_abs"] = f(KF["layer27_keys_mean_abs_error"], 2), f(KF["layer27_keys_mean_abs"], 2)
    fill["km_vmax"] = f(max(x["v_max"] for x in KM["layers"]), 1)
    fill["km_layers_over"] = ", ".join(str(x["layer"]) for x in KM["layers"] if x["k_max"] > 448)
if "kvfp8_fi_vs_bf16_fi" in Q:
    kq = Q["kvfp8_fi_vs_bf16_fi"]
    fill["kq_ppl_ref"], fill["kq_ppl_kv8"] = f(Q["bf16_fi"]["ppl"], 2), f(kq["ppl"], 1)
    fill["kq_ar_ref"], fill["kq_ar_kv8"] = f(R["bf16_fi"]["eval"]["arith_right"]), f(kq["arith_right"])
    ex = (load("q8_quality") or {}).get("excerpt", {})
    fill["kq_excerpt"] = esc(ex.get("kvfp8_fi_first", "")[:60].replace("\n", " ")) + "&hellip;"
    FIX = [("kvfp8_fi", "e4m3, scale 1.0 (<code>fp8</code>)", "448"), ("kvfp8_e5m2", "e5m2: 5 exponent bits, 2 fraction bits (<code>fp8_e5m2</code>)", "57,344"),
           ("kvfp8_skip", "e4m3, layers 0 and 27 kept in bf16", "448 (bf16 in those layers)"),
           ("kvfp8_pth", "e4m3, a scale per token and head (<code>fp8_per_token_head</code>)", "448 &times; its scale")]
    rows, ok = [], []
    for c, lab, mx in FIX:
        qq = Q.get(c + "_vs_bf16_fi") if c != "kvfp8_fi" else kq
        r = R.get(c)
        if not r:
            continue
        if not (r.get("start") or {}).get("started", True):
            er = r["start"].get("errors") or [""]
            er = next((x for x in er if "Error:" in x and "initialization failed" not in x), er[-1])
            er = re.sub(r"^\(EngineCore[^)]*\) ERROR \S+ \S+ \[[^\]]+\] ", "", er)
            rows.append(f"<tr><td>{lab}</td><td>{mx}</td><td colspan=\"4\">did not start: the start-up log reports <q>{esc(er[:220])}</q></td></tr>")
            continue
        room = LOG.get(c, {}).get("kv_tokens")
        tps = lng(r, "out_tok_s") if "long" in r else None
        rows.append(f"<tr><td>{lab}</td><td>{mx}</td><td>{f(qq['ppl'], 2) if qq and 'ppl' in qq else ''}</td>"
                    f"<td>{f(qq['arith_right']) if qq and 'arith_right' in qq else ''}</td><td>{f(room) if room else ''}</td>"
                    f"<td>{f(tps) if tps else 'not run'}</td></tr>")
        if qq and "ppl" in qq and c != "kvfp8_fi":
            ok.append((c, lab, qq["ppl"], room, tps))
    fill["kq_fix_rows"] = "".join(rows)
    sk = Q.get("kvfp8_skip_vs_bf16_fi")
    if sk and "ppl" in sk:
        fill["kq_skip_pct"] = f(sk["ppl_change_pct"], 2)
        fill["kq_skip_ar"] = f(sk["arith_right"])
        fill["kq_skip_p"] = f(sk["arith_mcnemar_p"], 2)
        fill["kq_skip_lost"], fill["kq_skip_won"] = f(sk["arith_only_ref_right"]), f(sk["arith_only_this_right"])
        fill["kq_skip_room"] = f(LOG["kvfp8_skip"]["kv_tokens"])
        fill["kq_skip_tps"] = f(lng(R["kvfp8_skip"], "out_tok_s"))
        fill["kq_skip_ratio"] = f(LOG["kvfp8_skip"]["kv_tokens"] / LOG["bf16_fi"]["kv_tokens"], 2)
        fill["kq_fix_short"] = (f"keeping the keys and values of layers 0 and 27 in bf16 repairs it (perplexity +{fill['kq_skip_pct']}%, "
                                f"room {fill['kq_skip_room']} tokens)")
    else:
        fill["kq_fix_short"] = "no repair tried here restored it"
    fill.setdefault("kq_fix_note", "")
if R.get("nvfp4"):
    nv = R["nvfp4"]
    fill["adv_nvfp4"] = ("NVFP4 (the 4-bit float format of Blackwell's tensor cores; the hardware course measured its matmul). "
                         "<code>--quantization nvfp4_per_token</code> started, printed <q>Quantizing 0 layers</q>, kept all 114 linear layers "
                         f"unquantized and ran as bf16 ({f(med(nv, 1), 2)} ms at one user; its perplexity and every top-1 token on the "
                         f"section 6 text equal bf16's): in vLLM 0.35.0 that option quantizes only "
                         "mixture-of-experts layers (<code>config/quantization.py</code> line 312) and needs a data-centre Blackwell card "
                         "(SM100, <code>online/nvfp4.py</code> line 237). A dense model gets nothing, and only the log says so. "
                         "Weight-only NVFP4 (<code>nvfp4_weight_only</code>) and NVFP4 checkpoints were not run.")

# ---- llama.cpp
LL = load("q8_llama")
if LL and isinstance(LL.get("bench", {}).get("qwen2.5-7B-instruct-Q4_K_M.gguf"), list):
    def tg(g, n):
        return [x for x in LL["bench"][g] if x["n_gen"] == n or (n == 0 and x["n_prompt"] == 512 and x["n_gen"] == 0)][0]["avg_ts"]
    GG = {"bf16": "qwen2.5-7B-instruct-bf16.gguf", "Q8_0": "qwen2.5-7B-instruct-Q8_0.gguf", "Q4_K_M": "qwen2.5-7B-instruct-Q4_K_M.gguf"}
    fill["ll_tg_q4"] = f(tg(GG["Q4_K_M"], 128), 1)
    fill["ll_ms_q4"] = f(1000 / tg(GG["Q4_K_M"], 128), 2)
    fill["ll_ms_bf16"] = f(1000 / tg(GG["bf16"], 128), 2)
    rows = []
    for n, g in GG.items():
        pp = LL["ppl"].get(g, {})
        kld = pp.get("mean_kld")
        same = pp.get("same_top_p")
        pv_ = pp.get("mean_ppl_q") or LL["ppl"][GG["Q4_K_M"]].get("mean_ppl_base")
        rows.append(f"<tr><td>{n}</td><td>{f(B['gguf_' + n]['read_gb'], 2)}</td><td>{f(B['gguf_' + n]['floor_ms'], 2)}</td>"
                    f"<td>{f(tg(g, 0))}</td><td>{f(tg(g, 128), 1)}</td><td>{f(1000 / tg(g, 128), 2)}</td>"
                    f"<td>{f(pv_, 3)}</td><td>{f(kld[0], 4) if kld else ''}</td><td>{(f(same[0], 2) + '%') if same else ''}</td></tr>")
    fill["adv_llama_rows"] = "".join(rows)
    q4p = LL["ppl"][GG["Q4_K_M"]]
    fill["ll_ppl_q4_pct"] = f(100 * (q4p["mean_ppl_q"] / q4p["mean_ppl_base"] - 1), 1)
    fill["ll_ppl_q8_pct"] = f(100 * (LL["ppl"][GG["Q8_0"]]["mean_ppl_q"] / q4p["mean_ppl_base"] - 1), 1)
    fill["ll_same_q8"], fill["ll_same_q4"] = f(LL["ppl"][GG["Q8_0"]]["same_top_p"][0], 1), f(q4p["same_top_p"][0], 1)
    fill["ll_ppl_bf16_own"] = f(LL["ppl"][GG["bf16"]]["ppl"], 3)
    bc = LL["bench"][GG["bf16"]][0].get("build_commit", "")
    fill["adv_llama_setup"] = (f"llama.cpp b13525, the course world's build (commit {esc(str(bc))}), GPU 0, every layer on the GPU, flash attention on, 8 CPU threads "
                               "(<code>src/code/q8_llama.py</code>). Speed: <code>llama-bench</code>, a 512-token prompt (pp512) and 128 "
                               "generated tokens at batch 1 (tg128), 5 repetitions each, mean. Quality: <code>llama-perplexity</code> on the "
                               "same 8 documents joined, context 1,024, 24 chunks (it scores the second half of each chunk); Q8_0 and Q4_K_M "
                               "against the bf16 file's saved logits: KL divergence (how far the whole next-token distribution moved) and "
                               "how often the most likely token is the same. The GGUF files are the course world's, made from the same "
                               "checkpoint (Q4_K_M with no importance matrix). Perplexity: each file's mean over the chunks as the KL runs print it "
                               f"(bf16 = the base those runs share; the bf16 run's own final estimate is {fill['ll_ppl_bf16_own']}). Not comparable "
                               "with vLLM's perplexity: other windows, other scoring.")


# ---- section 4: the floors at 16, 64 and 256 users (lesson 3's rule: a step takes at least the longer of its read and its arithmetic)
# read = weights + every user's cache at the sweep's mean decode context (512 prompt + half of 256 answer tokens = 640);
# arithmetic = the answers' tokens (layers at the format's roof, the output layer at the 16-bit roof) + the prompt tokens
# entering per step (the closed loop: prompt tokens / answer tokens x users, from the runs: 2 per user), layers at the format's roof
KVB = wv("model.7B.kv_bytes_per_token")
CTX = 512 + 256 // 2
LAYF = 2 * b16["linear_weights"]                  # FLOP per token in the 28 layers
OUTF = b16["output_layer_bytes"]                  # 2 FLOP per output weight = its bf16 bytes
_pr = {k: R[k]["sweep"]["64"]["repeats"][0]["summary"] for k in ("fp8", "awq")}
PPU = _pr["awq"]["in_tokens"] / _pr["awq"]["out_tokens"]   # prompt tokens per answer token = per user per step
assert all(abs(x["in_tokens"] / x["out_tokens"] - PPU) < 1e-9 for x in _pr.values())
fill["flop_tok"] = f((LAYF + OUTF) / 1e9, 2)
fill["flop_lay"], fill["flop_out"] = f(LAYF / 1e9, 2), f(OUTF / 1e9, 2)
fill["kv_pf_s"] = f(64 * 4096 * LAYF / (roof16 * 1e12), 1)    # the first 64 long prompts' layers at the 16-bit roof
fill["kv_awq"] = f(LOG["awq"]["kv_tokens"])
fill["xt_ctx"], fill["xt_ppu"], fill["xt_p64"] = f(CTX), f(PPU), f(PPU * 64)
XT = {}
for k, n, gb, rl in (("bf16", "bf16", b16["read_gb"], roof16), ("fp8", "fp8", b8["read_gb"], roof8), ("awq", "4-bit", b4["read_gb"], roof16)):
    for c in (16, 64, 256):
        w_ms, c_ms = gb / BW * 1e3, c * CTX * KVB / (BW * 1e9) * 1e3
        a_ms = (c * (1 + PPU) * LAYF / (rl * 1e12) + c * OUTF / (roof16 * 1e12)) * 1e3
        fl = max(w_ms + c_ms, a_ms)
        XT[(k, c)] = (n, w_ms, c_ms, a_ms, fl, c / fl * 1e3, SW[k][c][0])
_ord = lambda c, i: sorted(("bf16", "fp8", "awq"), key=lambda k: -XT[(k, c)][i])
assert _ord(16, 5)[0] == _ord(16, 6)[0] == "awq" and _ord(64, 5)[0] == _ord(64, 6)[0] == "fp8" and _ord(256, 5)[0] == _ord(256, 6)[0] == "fp8", "the floors no longer rank as measured"
fill["xt_rows"] = "".join(
    f"<tr><td>{c}</td><td>{n}</td><td class=\"n\">{f(w, 2)} + {f(cm, 2)}</td><td class=\"n\">{f(a, 2)}</td><td class=\"n\">{f(pt)}</td><td class=\"n\">{f(m)}</td></tr>"
    for c in (16, 64, 256) for k in ("bf16", "fp8", "awq") for (n, w, cm, a, fl, pt, m) in [XT[(k, c)]])
fill["xt_over"] = f(max(v[5] / v[6] for v in XT.values()), 1)
fill["l3_roof_pct"] = f(100 * wv("vllm.achieved_tflops_at_best") / roof16)
fill["xt_a64_bf16"], fill["xt_r64_bf16"] = f(XT[("bf16", 64)][3], 2), f(XT[("bf16", 64)][1] + XT[("bf16", 64)][2], 2)
fill["c64_bf16"] = f(SW["bf16"][64][0])
fill["awq_bf16_64_pct"] = f(100 * (SW["awq"][64][0] / SW["bf16"][64][0] - 1))
# lesson 3's step mix: the median gap between a request's tokens is a decode-only step (lesson 3: 25.5 ms at 256 users)
fill["itl64_bf16"] = f(wv("vllm.sweep.c64.itl_ms.median"), 2)
# ---- section 4: two kinds of step. Decode-only steps: the median gap between a request's tokens (measured);
# prompt work: each user's 256-token answer brings one 512-token prompt, so users / 256 prompts a step on average,
# each 512 x 13.05 GFLOP of layer arithmetic at the format's roof (modelled). Mean step = decode-only + users / 256 x a prompt.
ITL = {"bf16": {c: wv(f"vllm.sweep.c{c}.itl_ms.median") for c in (16, 64, 256)}}
for k in ("fp8", "awq"):
    ITL[k] = {c: med(R[k], c, "itl_ms.median") for c in (16, 64, 256)}
PR = {k: 512 * LAYF / ((roof8 if k == "fp8" else roof16) * 1e12) * 1e3 for k in ("bf16", "fp8", "awq")}
SK = {k: {c: c / (ITL[k][c] + c / 256 * PR[k]) * 1e3 for c in (16, 64, 256)} for k in ("bf16", "fp8", "awq")}
for c in (16, 64, 256):
    assert sorted(SK, key=lambda k: -SK[k][c]) == sorted(SK, key=lambda k: -SW[k][c][0]), ("step kinds misorder", c)
fill["sk_pr16"], fill["sk_pr8"] = f(PR["bf16"], 1), f(PR["fp8"], 1)
fill["sk_share16_n"] = f(256 / 16)
fill["sk_rows"] = "".join(
    f"<tr><td>{n}</td><td class=\"n\">{' / '.join(f(ITL[k][c], 2) for c in (16, 64, 256))}</td><td class=\"n\">{f(PR[k], 1)}</td>"
    f"<td class=\"n\">{' / '.join(f(SK[k][c]) for c in (16, 64, 256))}</td><td class=\"n\">{' / '.join(f(SW[k][c][0]) for c in (16, 64, 256))}</td></tr>"
    for k, n in (("bf16", "bf16"), ("awq", "4-bit (Marlin)"), ("fp8", "fp8 (W8A8)")))
IMP = {k: (64 / SW[k][64][0] * 1e3 - ITL[k][64]) / (64 / 256) for k in ("bf16", "fp8")}   # one prompt's cost the runs imply at 64 users
fill["sk_imp16"], fill["sk_imp8"], fill["sk_imp_ratio"] = f(IMP["bf16"]), f(IMP["fp8"]), f(IMP["bf16"] / IMP["fp8"], 1)
fill["sk_bf16_256"], fill["sk_awq_256"] = f(SK["bf16"][256]), f(SK["awq"][256])
fill["sk_lead64"] = f(100 * (SK["awq"][64] / SK["bf16"][64] - 1))
fill["sk_fp8_64"] = f(SK["fp8"][64])
fill["fp8_bf16_64"] = f(SW["fp8"][64][0] / SW["bf16"][64][0], 2)
fill["fp8_bf16_64_floor"] = f(XT[("fp8", 64)][5] / XT[("bf16", 64)][5], 1)
fill["pr_share64"] = f(100 * (SW["bf16"][64][0] / 256) / (SW["bf16"][64][0] / 64))   # prompts a second against steps a second (64 tokens a step)
fill["itl64_awq"], fill["itl64_fp8"] = f(med(R["awq"], 64, "itl_ms.median"), 2), f(med(R["fp8"], 64, "itl_ms.median"), 2)
fill["xt_a64_awq"], fill["xt_r64_awq"] = f(XT[("awq", 64)][3], 2), f(XT[("awq", 64)][1] + XT[("awq", 64)][2], 2)
fill["xt_a64_fp8"], fill["xt_r64_fp8"] = f(XT[("fp8", 64)][3], 2), f(XT[("fp8", 64)][1] + XT[("fp8", 64)][2], 2)
fill["xt_a256_bf16"], fill["xt_r256_bf16"] = f(XT[("bf16", 256)][3], 1), f(XT[("bf16", 256)][1] + XT[("bf16", 256)][2], 1)
fill["xt_a256_fp8"], fill["xt_r256_fp8"] = f(XT[("fp8", 256)][3], 1), f(XT[("fp8", 256)][1] + XT[("fp8", 256)][2], 1)
# lesson 3's own crossing (answers only, its 288-token contexts): B where (14.14 GB + B x 288 x KVB) / BW = B x 14.14 GFLOP / roof
_t16 = (LAYF + OUTF) / (roof16 * 1e12)
fill["x_bf16_l3"] = f(round(b16["read_gb"] / BW / (_t16 - 288 * KVB / (BW * 1e9)) / 5) * 5)

# ---- the summary
def pplc(k):
    q = Q.get(k) or {}
    return ("+" + f(q["ppl_change_pct"], 2) + "%") if "ppl_change_pct" in q else ""


SR = [("bf16", "bf16 (reference)", b16["read_gb"], c1_bf16, c256_bf16, LOG.get("bf16", {}).get("kv_tokens"), "", "the reference; the most memory per token"),
      ("fp8", "fp8 weights, W8A8", b8["read_gb"], SW.get("fp8", {}).get(1, (0, 0))[1], SW.get("fp8", {}).get(256, (0, 0))[0],
       LOG.get("fp8", {}).get("kv_tokens"), pplc("fp8"), "from between 16 and 64 users on the desk (measured): the fastest; faster than bf16 at every load measured; small quality cost"),
      ("awq", "4-bit AWQ, Marlin (W4A16)", b4["read_gb"], SW.get("awq", {}).get(1, (0, 0))[1], SW.get("awq", {}).get(256, (0, 0))[0],
       LOG.get("awq", {}).get("kv_tokens"), pplc("awq"), "up to between 16 and 64 users on the desk (measured), or little memory; check the quality cost first"),
      ("awq_triton", "4-bit AWQ, Triton kernel", b4["read_gb"], SW.get("awq_triton", {}).get(1, (0, 0))[1], SW.get("awq_triton", {}).get(256, (0, 0))[0],
       LOG.get("awq_triton", {}).get("kv_tokens"), pplc("awq_triton"), "never by choice: a fallback kernel; read the log")]
fill["sum_rows"] = "".join(f"<tr><td>{n}</td><td>{f(g, 2)}</td><td>{f(t1, 2)}</td><td>{f(t256)}</td><td>{f(kv) if kv else ''}</td><td>{pc}</td><td>{w}</td></tr>"
                           for k, n, g, t1, t256, kv, pc, w in SR)
if "kvfp8_fi_vs_bf16_fi" in Q:
    kq = Q["kvfp8_fi_vs_bf16_fi"]
    extra = ""
    for c, n in (("kvfp8_skip", "fp8 cache, layers 0 and 27 kept in bf16"),):
        qq = Q.get(c + "_vs_bf16_fi")
        if qq and "ppl" in qq:
            when = "long requests on this model" if qq["ppl_change_pct"] < 2 else "not on this model"
            extra += (f"<tr><td>{n} (FlashInfer)</td><td>{f(b16['read_gb'], 2)}</td><td></td><td></td><td>{f(LOG.get(c, {}).get('kv_tokens', 0))}</td>"
                      f"<td>+{f(qq['ppl_change_pct'], 2)}% (against bf16 on FlashInfer)</td><td>{when}</td></tr>")
    fill["sum_rows"] += (f"<tr><td>fp8 cache, scale 1.0 (FlashInfer)</td><td>{f(b16['read_gb'], 2)}</td><td></td><td></td><td>{f(LOG['kvfp8_fi']['kv_tokens'])}</td>"
                         f"<td>+{f(kq['ppl_change_pct'])}% (against bf16 on FlashInfer)</td><td>not on this model as it is</td></tr>") + extra
    fill["sum_kv"] = (f"fp8 keys and values, half the bytes per token: the room grows from {fill['kv_fi_bf16']} to {fill['kv_fi_fp8']} tokens, and 64 users with "
                      f"4,096-token prompts make {fill['kv_gain']} times the tokens a second; but with a scale of 1.0 the large keys of layers 0 and 27 "
                      f"(up to {fill.get('km_k27', '?')}, under e4m3's 448) lose too much and perplexity goes from {fill['kq_ppl_ref']} to {fill['kq_ppl_kv8']}; "
                      f"{fill['kq_fix_short']}.")
fill["sum_q"] = (f"the same inputs through each served configuration, against bf16 and a noise floor (other attention code: perplexity "
                 f"{fill['q_ppl_fi']}%, {fill['q_flip_fi']} top-1 flips): fp8 weights +{fill['q_ppl_fp8']}% and {fill['q_flip_fp8']} flips, "
                 f"4-bit +{fill['q_ppl_awq']}% and {fill['q_flip_awq']} flips, {fill['q_ar_awq_lost']} multiplications lost against "
                 f"{fill['q_ar_awq_won']} gained (p = {fill['q_ar_awq_p']}).")
data["summap"] = {"rows": [
    {"when": "Few users (the step is a weight read)", "what": "fewest bytes win, if the kernel keeps up",
     "num": f"4-bit with Marlin: {fill['c1_awq']} ms against bf16's {fill['c1_bf16']}", "c": C_AWQ},
    {"when": "Many users (the step is arithmetic)", "what": "a faster multiply wins: W8A8",
     "num": f"fp8 at 256 users: {fill['c256_fp8']} tokens/s against {fill['c256_bf16']}", "c": C_FP8},
    {"when": "Long requests (the cache room binds)", "what": "an 8-bit cache doubles the room, if the model survives it (measure)",
     "num": f"room {fill.get('kv_fi_bf16', '')} to {fill.get('kv_fi_fp8', '')} tokens", "c": C_KV},
    {"when": "Always", "what": "read the kernel line; measure quality beside a noise floor",
     "num": f"same 4-bit file, Triton kernel: {fill['c1_awqt']} ms", "c": "var(--line)"}]}

# ---- Advanced A6: the probe's single-run figures (src/course.md) against this page's
PROBE = {"bf16": 9.27, "fp8": 5.67, "awq_triton": 11.0}
_g = [(c1_bf16 if k == "bf16" else SW[k][1][1]) - v for k, v in PROBE.items()]
fill["probe_gap_lo"], fill["probe_gap_hi"] = f(min(_g), 2), f(max(_g), 2)
fill["w_triton_c1"], fill["w_fa2_c1"] = f(wv("vllm.backend.TRITON_ATTN_c1.tpot_ms.median"), 2), f(wv("vllm.backend.FLASH_ATTN_c1.tpot_ms.median"), 2)
fill["w_att_gap"] = f(wv("vllm.backend.FLASH_ATTN_c1.tpot_ms.median") - wv("vllm.backend.TRITON_ATTN_c1.tpot_ms.median"), 2)

fill["ctrl_c1"] = f(med(CTRL, 1), 2) if CTRL else ""
fill["gb_bf16"] = f(b16["read_gb"], 2)
fill["in_gb"] = f(wv("model.7B.input_table_gb"), 2)
fill["gib_sum"] = f((b16["read_gb"] + wv("model.7B.input_table_gb")) * 1e9 / 2**30, 2)
fill["gib_log"] = f(LOG["bf16"]["weights_gib"], 2)

fill["floor_bf16"], fill["floor_awq"] = f(b16["floor_ms"], 2), f(b4["floor_ms"], 2)

# ---- section 1: weights against the 7.6 billion parameters
fill["w_out_b"] = f(b16["output_layer_bytes"] / 2 / 1e9, 3)
fill["w_in_b"] = f(b16["input_table_bytes"] / 2 / 1e9, 3)
fill["w_lin_b"] = f(b16["linear_weights"] / 1e9, 2)
fill["w_tot_b"] = f((b16["linear_weights"] + b16["output_layer_bytes"] / 2 + b16["input_table_bytes"] / 2) / 1e9, 2)
_fg = [LOG[a]["free_after_warmup_gib"] - LOG[b]["free_after_warmup_gib"] for a, b in (("fp8", "fp8_fi"), ("bf16", "bf16_fi"))]
assert abs(_fg[0] - _fg[1]) < 0.02, _fg
fill["fi_free_gap"], fill["fi_free_gap16"] = f(_fg[0], 2), f(_fg[1], 2)               # less free memory after the warm-up with FlashInfer (start-up logs)
fill["triton_act_gib"], fill["marlin_act_gib"] = f(LOG["awq_triton"]["peak_activation_gib"], 2), f(LOG["awq"]["peak_activation_gib"], 2)

_ef = [float(fill[k].replace(",", "")) for k in ("q_edit_fp8", "q_edit_ref_ops", "q_edit_rep_ops")]
fill["q_edit_fp8_x"] = f((_ef[0] - _ef[1]) / (_ef[2] - _ef[1]), 1)     # from the printed numbers

if os.environ.get("Q8_DEV"):                       # a draft build: mark every number not yet measured
    import glob, re
    for fp in glob.glob(os.path.join(SRC, "parts", "*.html")):
        for k in re.findall(r"@@(\w+)@@", open(fp).read()):
            fill.setdefault(k, "[" + k + "]")
os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"fill": fill}, open(os.path.join(SRC, "out", "l8.json"), "w"), indent=1)
open(os.path.join(SRC, "parts", "22_js_q8_data.js"), "w").write(
    "// ---- Lesson 8's measured numbers for the figures: written by src/code/q8_numbers.py from src/runs/ (do not edit)\n"
    "window.L8=" + json.dumps(data, separators=(",", ":")) + ";\n")
print(len(fill), "numbers")
