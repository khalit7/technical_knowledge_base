"""l9_numbers.py: every number lesson 9's Reading tab prints, from this page's runs (src/runs/), its published inputs
(src/inputs/), lesson 8's llama.cpp scores and the course world's published.json. Writes out/l9.json
({"fill": {key: text as printed}}) and parts/22_js_l9_data.js (window.L9, for the figures).
build.sh replaces each @@key@@ in the page with fill[key]; an unknown key stops the build.
usage: python3 src/code/l9_numbers.py
"""
import json, os
from statistics import median
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
RUNS = os.path.join(SRC, "runs")
WD = os.path.join(SRC, "..", "..", "src", "world")
PUB = json.load(open(os.path.join(WD, "published.json")))
L8 = json.load(open(os.path.join(SRC, "..", "..", "quantization_for_serving", "src", "runs", "q8_llama.json")))
AP = json.load(open(os.path.join(SRC, "inputs", "apple_llamacpp_4167.json")))
GB, MIB, GIB = 1e9, 2 ** 20, 2 ** 30
BW = 1684.0        # GB/s: the card's measured DRAM read, the hardware course's world README (the course world README quotes it)


def f(v, d=0):     # half-up, thousands separated, as the page prints
    q = Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{q:,.{d}f}"


def load(n):
    return json.load(open(os.path.join(RUNS, n + ".json")))


def tg(rows):      # the generation row of a llama-bench pair
    return next(r for r in rows if r["n_gen"] > 0)["avg_ts"]


def pp(rows):
    return next(r for r in rows if r["n_prompt"] > 0)["avg_ts"]


def sig(v, n=2):  # n significant digits, always as a plain decimal (no exponent)
    from math import floor, log10
    v = float(v)
    d = max(n - 1 - int(floor(log10(abs(v)))), 0)
    return f"{round(v, d):.{d}f}"


def andlist(xs):
    return ", ".join(xs[:-1]) + " and " + xs[-1]


fill, data = {}, {}
MB, CPU, GPU, OFF, BY = load("l9_membw"), load("l9_cpu"), load("l9_gpu"), load("l9_offload"), load("l9_bytes")
SRV, OL, EX = load("l9_server"), load("l9_ollama"), load("l9_extra")
FILES = ["bf16", "Q8_0", "Q4_K_M"]
G = BY["gguf"]

# ---- bandwidths
mbw = {r["threads"]: median(r["gbs"][1:] if len(r["gbs"]) > 5 else r["gbs"]) for r in MB["rows"]}
CBW = mbw[8]
fill["bw"] = f(BW)
fill["bw_raw"] = f(BW).replace(",", "")
fill["cpu_bw"] = f(CBW, 1)
fill["cpu_bw_1t"] = f(mbw[1], 1)
fill["membw_rows"] = andlist([f(mbw[t], 1) for t in sorted(mbw)])
fill["bw_ratio"] = f(BW / CBW)

# ---- bytes
rd = {k: G[k]["bytes_read_per_step"] / GB for k in FILES}
fb = {k: G[k]["file_bytes"] / GB for k in FILES}
fill["rd_bf16"], fill["rd_q8"], fill["rd_q4"] = f(rd["bf16"], 2), f(rd["Q8_0"], 2), f(rd["Q4_K_M"], 2)
fill["bf16_file_gb"], fill["q8_file_gb"], fill["q4_file_gb"] = f(fb["bf16"], 2), f(fb["Q8_0"], 2), f(fb["Q4_K_M"], 2)
fill["q4_file_ratio"] = f(fb["bf16"] / fb["Q4_K_M"], 1)
LIN = G["bf16"]["bytes_read_per_step"] / 2          # multiplied weights (2 bytes each in bf16)
fill["lin_weights_b"] = f(LIN / 1e9, 2)
bits_q4 = G["Q4_K_M"]["bytes_read_per_step"] * 8 / LIN
fill["bits_q4"] = f(bits_q4, 2)
fill["rd_ratio_bf16_q4"] = f(rd["bf16"] / rd["Q4_K_M"], 1)

# ---- measured speeds
ctg = {k: tg(CPU["files"][k]) for k in FILES}
gtg = {k: tg(GPU["files"][k]) for k in FILES}
fill["cpu_tg_bf16"], fill["cpu_tg_q8"], fill["cpu_tg_q4"] = f(ctg["bf16"], 2), f(ctg["Q8_0"], 2), f(ctg["Q4_K_M"], 2)
fill["gpu_tg_q8"], fill["gpu_tg_q4"] = f(gtg["Q8_0"], 1), f(gtg["Q4_K_M"], 1)
fill["gpu_ms_q8"], fill["gpu_ms_q4"] = f(1000 / gtg["Q8_0"], 2), f(1000 / gtg["Q4_K_M"], 2)
fill["gpu_ms_bf16"] = f(1000 / gtg["bf16"], 2)
L8F = json.load(open(os.path.join(SRC, "..", "..", "quantization_for_serving", "src", "out", "l8.json")))["fill"]
fill["l8_c1_bf16"], fill["l8_c1_fp8"], fill["l8_c1_awq"] = L8F["c1_bf16"], L8F["c1_fp8"], L8F["c1_awq"]   # vLLM, one user, ms a token
fill["fl_gpu_q8"], fill["fl_gpu_q4"] = f(rd["Q8_0"] / BW * 1000, 2), f(rd["Q4_K_M"] / BW * 1000, 2)
fill["ratio_gpu_cpu_q4"] = f(gtg["Q4_K_M"] / ctg["Q4_K_M"])
fill["ratio_gpu_cpu_bf16"] = f(gtg["bf16"] / ctg["bf16"])
fill["cpu_q4_vs_bf16"] = f(ctg["Q4_K_M"] / ctg["bf16"], 1)
cceil = {k: CBW / rd[k] for k in FILES}
gceil = {k: BW / rd[k] for k in FILES}
ceff = {k: 100 * ctg[k] / cceil[k] for k in FILES}
geff = {k: 100 * gtg[k] / gceil[k] for k in FILES}
fill["cpu_ceil_q4"], fill["gpu_ceil_q4"] = f(cceil["Q4_K_M"], 1), f(gceil["Q4_K_M"])
fill["cpu_eff_lo"], fill["cpu_eff_hi"] = f(min(ceff.values())), f(max(ceff.values()))
fill["gpu_eff_lo"], fill["gpu_eff_hi"] = f(min(geff.values())), f(max(geff.values()))
fill["cpu_eff_q4"] = f(ceff["Q4_K_M"])
LBL = {"bf16": "bf16 (16 bits)", "Q8_0": "Q8_0 (8 bits)", "Q4_K_M": "Q4_K_M (4 bits)"}
fill["bw_rows"] = "".join(
    f"<tr><td>{LBL[k]}</td><td>{f(rd[k], 2)}</td><td>{f(cceil[k], 1)}</td><td>{f(ctg[k], 2)}</td>"
    f"<td>{f(gceil[k])}</td><td>{f(gtg[k], 1)}</td></tr>" for k in FILES)
thr = {r["n_threads"]: r["avg_ts"] for r in CPU["threads"]["Q4_K_M"]}
fill["thr_rows"] = andlist([f(thr[t], 2) for t in sorted(thr)])
fill["thr1_gbs"] = f(thr[1] * rd["Q4_K_M"], 1)
fill["cpu_pred_q4"] = f(ctg["Q8_0"] * rd["Q8_0"] / rd["Q4_K_M"], 1)
cpp = {k: pp(CPU["files"][k]) for k in FILES}
gpp = {k: pp(GPU["files"][k]) for k in FILES}
fill["cpu_pp_q4"], fill["cpu_pp_bf16"] = f(cpp["Q4_K_M"]), f(cpp["bf16"])
fill["cpu_ttft_q4_s"] = f(512 / cpp["Q4_K_M"], 1)
fill["gpu_ttft_q4_ms"] = f(512 / gpp["Q4_K_M"] * 1000)
OUT_W = G["bf16"]["named_bytes"]["output.weight"] / 2  # the output layer's weights: llama-bench computes it only for the last prompt token
flop_tok = 2 * (LIN - OUT_W)                            # multiply-adds per prompt token, attention left out
fill["cpu_tflops"] = f(cpp["bf16"] * flop_tok / 1e12, 1)
fill["gpu_tflops"] = f(gpp["bf16"] * flop_tok / 1e12)
fill["pp_ratio"] = f(gpp["bf16"] / cpp["bf16"])
KVTOK = 57344                                        # bytes a token, the 7B in 16 bits (world numbers.json)
fill["kv8k_gb"] = f(8000 * KVTOK / GB, 2)
fill["kv8k_pct"] = f(100 * 8000 * KVTOK / G["Q4_K_M"]["bytes_read_per_step"])

# ---- published: Llama 3.1 70B, H200, EPYC
l70 = PUB["llama31_70b_multiplied_weights_per_decode_token_calc"]["value"]
l70gb = l70 * bits_q4 / 8 / GB
fill["l70_weights"] = f(l70 / 1e9, 1)
fill["l70_q4_gb"] = f(l70gb)
fill["l70_q4_h200_ms"] = f(l70gb / (PUB["h200_sxm_memory_bandwidth"]["value"] * 1000) * 1000, 1)
EPYC = 12 * 6400e6 * 8 / GB                          # 12 channels of DDR5-6400, 8 bytes a transfer: 614.4 GB/s
fill["l70_epyc_tps"] = f(EPYC / l70gb)
fill["q6_all_gb"] = f(LIN * 210 * 8 / 256 / 8 / GB, 2)

# ---- section 1: the files byte by byte
st = BY["safetensors"]
fill["st_len_hex"] = "<code>" + st["first"]["first_bytes_hex"][0][:23] + "</code>"
fill["st_hdr_len"] = f(st["first"]["header_len"])
e = st["entries"]["model.embed_tokens.weight"]
fill["st_entry"] = ('<code>"model.embed_tokens.weight":{"dtype":"BF16","shape":[' + ",".join(map(str, e["shape"])) +
                    '],"data_offsets":[' + ",".join(map(str, e["data_offsets"])) + ']}</code>')
fill["st_bytes_gb"] = f(st["bytes_total"] / GB, 2)
fill["st_tensors"] = f(st["tensors"])
q4 = G["Q4_K_M"]
fill["gg_tensors"], fill["gg_kv"] = f(q4["tensor_count"]), f(q4["kv_count"])
top = {x["key"]: x for x in q4["fields_top"]}
sel = {x["key"]: x for x in q4["fields_selected"]}
fill["gg_vocab"] = f(int(top["tokenizer.ggml.tokens"]["value"].split()[-1]))
fill["gg_merges"] = f(int(top["tokenizer.ggml.merges"]["value"].split()[-1]))
k = "tokenizer.chat_template"                        # entry = 8-byte key length + key + 4-byte type + 8-byte length + text
fill["gg_tmpl_bytes"] = f(sel[k]["bytes"] - (8 + len(k) + 4 + 8))
fill["gg_eos"] = str(sel["tokenizer.ggml.eos_token_id"]["value"])
q14 = next(t for t in q4["table"] if t["name"] == "blk.14.attn_q.weight")
fill["gg_q14_off"] = f(q14["offset"] - q4["header_bytes"])
fill["gg_hdr"] = f(q4["header_bytes"])
fill["gg_hdr_mb"] = f(q4["header_bytes"] / 1e6, 2)
fill["gg_tok_pct"] = f(100 * q4["tokenizer_bytes"] / q4["header_bytes"], 1)
fill["gg_data_gb"] = f((q4["file_bytes"] - q4["header_bytes"]) / GB, 2)
b16 = G["bf16"]
fill["gg_bf16_file"] = f(b16["file_bytes"])
fill["gg_bf16_tensors"] = f(b16["bytes_total_tensors"])
fill["gg_bf16_hdr_mb"] = f((b16["file_bytes"] - b16["bytes_total_tensors"]) / 1e6, 2)


def hexhtml(rows, cls):     # cls(i) -> class letter for byte i, or ''
    out, i = [], 0
    for row in rows:
        cells = []
        for b in row.split():
            c = cls(i)
            cells.append(f'<span class="{c}">{b}</span>' if c else b)
            i += 1
        out.append(" ".join(cells))
    return "\n".join(out)


fill["hex_st"] = hexhtml(st["first"]["first_bytes_hex"][:4], lambda i: "a" if i < 8 else "b")
fill["hex_gg"] = hexhtml(q4["first_bytes_hex"][:4],
                         lambda i: "a" if i < 4 else "c" if i < 8 else "d" if i < 16 else "e" if i < 24 else "b" if i < 52 else "")

# ---- section 2: one Q8_0 block
B8 = BY["blocks"]["q8_0"]
o32 = B8["orig32"]
fill["q8_orig8"] = ", ".join(f"{x:g}" for x in o32[:8])
fill["q8_absmax"] = f"{B8['absmax_orig']:g}"
fill["q8_maxw"] = f"{[w for w in B8['orig32'] if abs(w) == B8['absmax_orig']][0]:g}".replace("-", "&minus;")   # the largest weight with its sign
fill["q8_d"] = sig(B8["d"], 4)
fill["q8_d_hex"] = "<code>" + B8["bytes_hex"][0][:5] + "</code>"
fill["q8_w0"] = f"{o32[0]:g}"
fill["q8_w0_ratio"] = f(o32[0] / B8["d"], 2)
fill["q8_w0_deq"] = f"{B8['deq32'][0]:.3g}"
err8_0 = abs(B8["codes32"][0] * B8["d"] - o32[0])
fill["q8_w0_err"] = sig(err8_0, 1)
fill["q8_maxerr"] = sig(B8["max_abs_err"])
fill["q8_rmserr"] = sig(B8["rms_err"])
fill["q8_relerr"] = f(100 * B8["rms_err"] / B8["rms_orig"], 2)
fill["q8_halfstep"] = sig(B8["d"] / 2)
fill["hex_q8"] = hexhtml(B8["bytes_hex"][:2] + [" ".join(B8["bytes_hex"][2].split()[:2])], lambda i: "a" if i < 2 else "b")   # the block's 34 bytes only (l9_bytes.py pads the last row)

# ---- section 3: one Q4_K super-block, the recipe, lesson 8's scores
B4 = BY["blocks"]["q4_k"]
s0 = B4["subblocks"][0]
fill["q4_d"] = sig(B4["d"], 3)
fill["q4_dmin"] = sig(B4["dmin"], 3)
fill["q4_s0"], fill["q4_m0"] = str(s0["scale6"]), str(s0["min6"])
fill["q4_step0"] = f"{s0['scale']:.4g}"
fill["q4_min0"] = f"{s0['min']:.4g}"
fill["q4_top0"] = f"{15 * s0['scale'] - s0['min']:.4g}"
fill["q4_w0_deq"] = f"{B4['deq32'][0]:.4g}"
err4_0 = abs(B4["deq32"][0] - o32[0])
fill["q4_w0_err"] = sig(err4_0)
fill["q4_vs_q8_w0"] = f(err4_0 / err8_0)
fill["q4_relerr"] = f(100 * B4["rms_err"] / B4["rms_orig"], 1)
mix = q4["mix"]
fill["mix_q4k_n"], fill["mix_q4k_gb"] = f(mix["Q4_K"]["tensors"]), f(mix["Q4_K"]["bytes"] / GB, 2)
fill["mix_q6k_n"], fill["mix_q6k_gb"] = f(mix["Q6_K"]["tensors"]), f(mix["Q6_K"]["bytes"] / GB, 2)
ql = q4["q6k_layers"]["attn_v.weight"]
fill["q6_layers_n"] = str(len(ql))
fill["q6_layers"] = andlist([str(x) for x in ql])
pq = L8["ppl"]
r8, r4 = pq["qwen2.5-7B-instruct-Q8_0.gguf"], pq["qwen2.5-7B-instruct-Q4_K_M.gguf"]
fill["l8_ppl_q8"] = f(100 * (r8["mean_ppl_q"] / r8["mean_ppl_base"] - 1), 1)
fill["l8_ppl_q4"] = f(100 * (r4["mean_ppl_q"] / r4["mean_ppl_base"] - 1), 1)
fill["l8_same_q8"], fill["l8_same_q4"] = f(r8["same_top_p"][0], 1), f(r4["same_top_p"][0], 1)

# ---- section 5: partial offload
sw = {r["n_gpu_layers"]: r for r in OFF["sweep"]["Q4_K_M"] if r["n_gen"] > 0}
swp = {r["n_gpu_layers"]: r["avg_ts"] for r in OFF["sweep"]["Q4_K_M"] if r["n_prompt"] > 0}
LB = q4["layer_bytes"]
OUTB = q4["named_bytes"]["output.weight"] + q4["named_bytes"]["output_norm.weight"]
TOT = sum(LB) + OUTB
assert abs(TOT - q4["bytes_read_per_step"]) < 1e6, (TOT, q4["bytes_read_per_step"])
NL = len(LB)


def gpu_bytes(ngl):        # llama.cpp: parts 0..27 are the layers, part 28 the output layer; the last ngl parts go to the GPU
    start = max(NL + 1 - ngl, 0)
    return sum(LB[i] for i in range(start, NL)) + (OUTB if ngl >= 1 else 0)


t_cpu, t_gpu = 1000 / sw[0]["avg_ts"], 1000 / sw[99]["avg_ts"]
c_eff, g_eff = rd["Q4_K_M"] / t_cpu * 1000, rd["Q4_K_M"] / t_gpu * 1000


def pred(ngl):
    gb = gpu_bytes(ngl) / GB
    cb = TOT / GB - gb
    return 1 / (cb / c_eff + gb / g_eff)


fill["t_cpu_ms"], fill["t_gpu_ms"] = f(t_cpu, 1), f(t_gpu, 2)
fill["cpu_eff_gbs"], fill["gpu_eff_gbs"] = f(c_eff, 1), f(g_eff)
fill["gpu_eff_raw"] = f(g_eff).replace(",", "")
H = 16
hg = gpu_bytes(H) / GB
hc = TOT / GB - hg
fill["half_ngl"], fill["half_blocks"] = str(H), str(H - 1)
fill["half_gpu_gb"], fill["half_cpu_gb"] = f(hg, 2), f(hc, 2)
fill["half_gpu_pct"] = f(100 * hg / (TOT / GB))
fill["half_cpu_pct"] = f(100 - 100 * hg / (TOT / GB))
fill["half_cpu_frac"], fill["half_gpu_frac"] = f(hc / (TOT / GB), 3), f(hg / (TOT / GB), 3)   # 3 places, so the printed sum gives the printed result
hp_ms = hc / (TOT / GB) * t_cpu + hg / (TOT / GB) * t_gpu
fill["half_pred_ms"] = f(hp_ms, 1)
fill["half_pred_tps"] = f(1000 / hp_ms, 1)
fill["half_tg"] = f(sw[H]["avg_ts"], 1)
fill["half_vs_cpu"] = f(sw[H]["avg_ts"] / ctg["Q4_K_M"], 1)
fill["half_cpu_share_pct"] = f(100 * hc / (TOT / GB) * t_cpu / hp_ms)
# review round 1: time against speed. The sweep's own ends; the time a token at -ngl 16; the time each layer moved saves
fill["sw0_tg"], fill["sw99_tg"] = f(sw[0]["avg_ts"], 1), f(sw[99]["avg_ts"], 1)
fill["half_ms"] = f(1000 / sw[H]["avg_ts"], 1)
fill["half_vs_sw0"] = f(sw[H]["avg_ts"] / sw[0]["avg_ts"], 1)
fill["half_time_pct"] = f(100 * sw[0]["avg_ts"] / sw[H]["avg_ts"])            # time a token at -ngl 16, % of the CPU's
fill["off_ms_layer"] = f((1000 / sw[4]["avg_ts"] - 1000 / sw[28]["avg_ts"]) / 24, 1)   # measured, layers 4 to 27 moved
fill["off_ms_layer_pred"] = f(sum(LB[i] for i in range(1, NL)) / (NL - 1) / GB * (1000 / c_eff - 1000 / g_eff), 1)  # the sum: a layer's bytes at the two paces
fill["ngl28_ms"] = f(1000 / sw[28]["avg_ts"], 1)
# review round 2: exactly half the bytes, by the sum; the output layer (moved first) against a layer
hs_ms = 0.5 * t_cpu + 0.5 * t_gpu
fill["halfx_ms"], fill["halfx_x"] = f(hs_ms, 1), f(t_cpu / hs_ms, 1)
fill["out_ms"] = f(OUTB / GB * (1000 / c_eff - 1000 / g_eff), 1)
fill["out_gb"] = f(OUTB / GB, 2)
fill["first4_ms"] = f((t_cpu - 1000 / sw[4]["avg_ts"]) / 4, 1)
# a smaller file wholly on the card (step small) against the split 4-bit file
SM = json.load(open(os.path.join(RUNS, "l9_small.json")))
q3tg = [x for x in SM["bench"]["Q3_K_M"] if x["n_gen"] == 128][0]["avg_ts"]
_sb = B4["subblocks"]
fill["q4_s_lo"], fill["q4_s_hi"] = str(min(x["scale6"] for x in _sb)), str(max(x["scale6"] for x in _sb))
fill["q4_step_x"] = f(max(x["scale"] for x in _sb) / min(x["scale"] for x in _sb), 1)
fill["q4_s_err"] = f(100 * 0.5 / min(x["scale6"] for x in _sb), 1)          # largest rounding of a step to a whole multiple, %
fill["q4_vs_q8_rel"] = f(float(fill["q4_relerr"]) / float(fill["q8_relerr"]))
fill["q4_emb_gb"] = f(q4["named_bytes"]["token_embd.weight"] / GB, 2)
fill["q3_file_gb"], fill["q3_rd_gb"] = f(SM["file_bytes"] / GB, 2), f(SM["bytes_read_per_step"] / GB, 2)
fill["q3_tg"] = f(q3tg, 1)
fill["q3_mem_gb"] = f(SM["gpu_mem_peak_mib"] * MIB / GB, 2)
fill["q3_ppl"] = f(100 * (SM["ppl"]["mean_ppl_q"] / SM["ppl"]["mean_ppl_base"] - 1), 1)
fill["q3_same"] = f(SM["ppl"]["same_top_p"], 1)
fill["ngl24_mem_gb"] = f(OFF["gpu_mem_peak_mib"]["24"] * MIB / GB, 2)
# the 3-bit file whole against the 4-bit split at -ngl 24, as the context grows: the whole file keeps all 28 layers'
# KV cache on the card, the split 23 (layers 5 to 27); the measured peaks are with llama-bench's short cache (256 tokens)
KVL = 57344 / 28                                         # bytes a token a layer (lesson 1's 56 KiB a token)
q3m, n24m = SM["gpu_mem_peak_mib"] * MIB, OFF["gpu_mem_peak_mib"]["24"] * MIB
fill["q3_level_tok"] = f(round(256 + (n24m - q3m) / (KVL * 5), -2))   # both peaks already hold 256 tokens' cache
fill["q3_mem_32k"] = f((q3m + 28 * KVL * (32768 - 256)) / GB, 2)
fill["ngl24_mem_32k"] = f((n24m + 23 * KVL * (32768 - 256)) / GB, 2)
fill["q3_vs_ngl24"] = f(q3tg / sw[24]["avg_ts"], 1)
errs = [abs(pred(n) / sw[n]["avg_ts"] - 1) * 100 for n in sw]
fill["off_pred_err"] = f(max(errs))
fill["off_rows"] = andlist([f"{f(sw[n]['avg_ts'], 1)} ({'all 29' if n == 99 else n})" for n in sorted(sw)])
fill["ngl24_gpu_gb"], fill["ngl24_cpu_gb"] = f(gpu_bytes(24) / GB, 2), f(TOT / GB - gpu_bytes(24) / GB, 2)
fill["ngl24_pred"], fill["ngl24_tg"] = f(pred(24), 1), f(sw[24]["avg_ts"], 1)
fill["ngl28_tg"] = f(sw[28]["avg_ts"], 1)
mem = OFF["gpu_mem_peak_mib"]
fill["mem_0_gb"], fill["mem_all_gb"] = f(mem["0"] * MIB / GB, 2), f(mem["99"] * MIB / GB, 2)
fill["pp_ngl0"] = f(swp[0])
fill["pp_nopo"] = f(pp(OFF["nopo"]["Q4_K_M"]))
fill["pp_ngl0_s"] = f(512 / swp[0], 2)
fill["pp_ngl0_gbs"] = f(rd["Q4_K_M"] / (512 / swp[0]))
data["off"] = {"rows": [{"ngl": n, "tg": sw[n]["avg_ts"], "pred": pred(n), "gpu_gb": gpu_bytes(n) / GB,
                         "mem_gb": mem[str(n)] * MIB / GB if str(n) in mem else None} for n in sorted(sw)],
               "cpu_only": ctg["Q4_K_M"], "tot_gb": TOT / GB}

# ---- section 6: llama-server and Ollama
S = EX["server"]
import re
def logmib(pat, lines):
    for l in lines:
        m = re.search(pat, l)
        if m:
            return float(m.group(1))
    raise KeyError(pat)


sl = S["log"]
m_model = logmib(r"CUDA0 model buffer size = +([\d.]+) MiB", sl)
m_kv = logmib(r"CUDA0 KV buffer size = +([\d.]+) MiB", sl)
m_comp = logmib(r"CUDA0 compute buffer size = +([\d.]+) MiB", sl)
m_cpu = logmib(r"CPU_Mapped model buffer size = +([\d.]+) MiB", sl)
fill["srv_model_mib"], fill["srv_kv_mib"], fill["srv_compute_mib"] = f(m_model), f(m_kv), f(m_comp)
fill["srv_cpu_mib"] = f(m_cpu)
fill["srv_smi_mib"] = f(S["nvidia_smi_used_mib"])
_bd = [re.search(r"CUDA0 \(RTX 5090\)\s*\|\s*\d+ = \d+ \+ \((\d+) =.*\)\s*\+\s*(-?\d+)\s*\|", l) for l in S["log"]]
_bd = [m for m in _bd if m][-1]                 # the end-of-run breakdown: self, then "unaccounted"
fill["srv_unacc_mib"] = _bd.group(2)
fill["srv_smi_gb"] = f(S["nvidia_smi_used_mib"] * MIB / GB, 2)
fill["srv_kv_pct_smi"] = f(100 * m_kv / S["nvidia_smi_used_mib"])
fill["srv_8g_left"] = f(8 * GIB / GB - S["nvidia_smi_used_mib"] * MIB / GB, 1)   # an 8 GiB card
assert abs(int(_bd.group(1)) + int(_bd.group(2)) - S["nvidia_smi_used_mib"]) <= 2
ctx = S["props"]["n_ctx"]
fill["srv_ctx"] = f(ctx)
fill["srv_slots"] = str(S["props"]["total_slots"])
assert abs(ctx * KVTOK / MIB - m_kv) < 1
g, c = SRV["gpu"], SRV["cpu"]
fill["srv_tpot"] = f(g["tpot_ms_median"], 2)
fill["srv_ttft"] = f(g["ttft_ms_median"], 1)
pts = [r["usage"]["prompt_tokens"] for r in g["requests"]]
fill["srv_prompt_lo"], fill["srv_prompt_hi"] = f(min(pts)), f(max(pts))
cached = {r["timings"]["cache_n"] for r in g["requests"]}
assert len(cached) == 1, cached                       # the same opening tokens, kept from the request before
fill["srv_cached"] = str(cached.pop())
pn = [r["timings"]["prompt_n"] for r in g["requests"]]
fill["srv_pn_lo"], fill["srv_pn_hi"] = f(min(pn)), f(max(pn))
fill["srv_cpu_tpot"] = f(c["tpot_ms_median"], 1)
fill["srv_cpu_ttft"] = f(c["ttft_ms_median"])
fill["srv_cpu_long_ttft"] = f(max(r["ttft_ms"] for r in c["requests"]))
need = m_model + m_kv + m_comp
fill["srv_need_gib"] = f(need / 1024, 2)
fill["srv_kv_pct"] = f(100 * m_kv / need)
fill["srv_sum_gib"] = f(need / 1024, 2)
fill["srv_sum_gb"] = f(need * MIB / GB, 1)
fill["kv_8k_mib"] = f(8192 * KVTOK / MIB)
O = EX["ollama_cuda"]
ol_ctx = O["ps_after_first"]["models"][0]["context_length"]
fill["ol_ctx"] = f(ol_ctx)
olv = [l for l in O["log"] if "vram-based default context" in l][0]
fill["ol_vram"] = re.search(r'total_vram="([\d.]+) GiB"', olv).group(1)
fill["ol_long_n"] = f(OL["long_document"]["default"]["prompt_eval_count"])
fill["ol_long_raw"] = str(OL["long_document"]["default"]["prompt_eval_count"])
# review round 1: a long conversation against one long message, num_ctx 4096 (step trunc)
TR = json.load(open(os.path.join(RUNS, "l9_trunc.json")))
fill["tr_msgs"] = str(TR["long_chat"]["messages"])
fill["tr_words"] = f(TR["long_chat"]["words"])
fill["tr_kept"] = f(TR["long_chat"]["prompt_eval_count"])
assert TR["long_chat"]["error"] is None and "PELICAN" not in TR["long_chat"]["answer"].upper()
fill["tr_one_words"] = f(TR["one_message"]["words"])
fill["tr_one_tok"] = f(json.loads(TR["one_message"]["error"])["error"]["n_prompt_tokens"])
ol_kv4k = logmib(r"CUDA0 KV buffer size = +([\d.]+) MiB", [l for l in O["log"]][::-1])   # the last load: num_ctx 4096
fill["ol_kv4k_mib"] = f(ol_kv4k)
assert abs(4096 * KVTOK / MIB - ol_kv4k) < 1
ol_t = [x["eval_duration"] / 1e6 / x["eval_count"] for x in O["gens"]]
fill["ol_tpot"] = f(median(ol_t), 2)
fill["ol_vk_tpot"] = f(median(x["eval_duration"] / 1e6 / x["eval_count"] for x in OL["gens"]), 2)
ol_load = O["gens"][0]["load_duration"] / 1e9
pr = S["props"]["params"]
fill["gg_temp"], fill["gg_topk"] = f"{pr['temperature']:.1f}", str(pr["top_k"])
fill["gg_topp"], fill["gg_rep"] = f"{pr['top_p']:.1f}", f"{pr['repeat_penalty']:.2f}"
keep = re.search(r"OLLAMA_KEEP_ALIVE:(\S+)", " ".join(O["log"]))
keep_txt = {"5m0s": "5 minutes"}.get(keep.group(1) if keep else "", keep.group(1) if keep else "5m0s")
par = re.search(r"OLLAMA_NUM_PARALLEL:(\d+)", " ".join(O["log"]))
rows = [
    ("Context length", f"{f(ctx)} (the model's own, if the card holds it)",
     f"{f(ol_ctx)} here, from the card's {fill['ol_vram']} GiB (4,096 under 24 GiB); a long chat loses its oldest messages"),
    ("Requests served at once", f"{S['props']['total_slots']} at once, sharing one cache", f"{par.group(1) if par else '1'}"),
    ("KV cache on the card", f"{f(m_kv)} MiB", f"{f(m_kv)} MiB at {f(ol_ctx)} tokens"),
    ("Sampling", f"from the file: temperature {fill['gg_temp']}, top-k {fill['gg_topk']}, top-p {fill['gg_topp']}",
     "its own: temperature 0.8, top-k 40, top-p 0.9 (<code>api/types.go</code>); these runs set temperature 0"),
    ("Model loaded", f"at start ({f(g['ready_s'], 1)} s until ready)",
     f"on the first request ({f(ol_load, 1)} s), unloaded {keep_txt} after the last"),
]
fill["def_rows"] = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c_}</td></tr>" for a, b, c_ in rows)
data["mem"] = {"model": m_model, "kv_per_tok_mib": KVTOK / MIB, "compute": m_comp, "ctx": ctx, "card_gib": 32}

# ---- section 7: Apple silicon (published) and phones
cols = AP["cols"]
ap = [dict(zip(cols, r)) for r in AP["rows"]]
AQ4 = 3.56 * GIB / GB
fill["ap_q4_gb"] = f(AQ4, 2)
for r in ap:
    r["ceil"] = r["bw_gbs"] / AQ4
    r["eff"] = 100 * r["q4_tg"] / r["ceil"]
effs = sorted(r["eff"] for r in ap)
fill["ap_eff_lo"], fill["ap_eff_hi"] = f(effs[0]), f(effs[-1])
mid = median(effs)
fill["ap_eff_mid"] = f(mid)
SHOW = ["M1", "M1 Pro", "M1 Max", "M2 Ultra", "M3 Max", "M4 Pro", "M4 Max", "M5", "M5 Max", "M5 Ultra"]
trs = [f"<tr><td>{r['chip']} ({r['gpu_cores']})</td><td>{f(r['bw_gbs'])}</td><td>{f(r['ceil'])}</td>"
       f"<td>{f(r['q4_tg'], 1)}</td><td>{f(r['eff'])}%</td></tr>" for r in ap]
trs.append(f"<tr><td><i>The desk's CPU</i> (8 threads)</td><td><i>{f(CBW, 1)} measured</i></td><td><i>{f(cceil['Q4_K_M'], 1)}</i></td>"
           f"<td><i>{f(ctg['Q4_K_M'], 1)}</i></td><td><i>{f(ceff['Q4_K_M'])}%</i></td></tr>")
trs.append(f"<tr><td><i>The desk's RTX 5090</i></td><td><i>{f(BW)} measured</i></td><td><i>{f(gceil['Q4_K_M'])}</i></td>"
           f"<td><i>{f(gtg['Q4_K_M'], 1)}</i></td><td><i>{f(geff['Q4_K_M'])}%</i></td></tr>")
fill["ap_rows"] = "".join(trs)
A = {r["chip"]: r for r in ap}
fill["ap_m1pro_bw"], fill["ap_m1pro_tg"] = f(A["M1 Pro"]["bw_gbs"]), f(A["M1 Pro"]["q4_tg"], 1)
fill["ap_m5u_bw"], fill["ap_m5u_tg"] = f(A["M5 Ultra"]["bw_gbs"]), f(A["M5 Ultra"]["q4_tg"], 1)
fill["ap_vs_cpu"] = f(A["M5 Ultra"]["bw_gbs"] / CBW)
fill["ap_vs_gpu"] = f(100 * A["M5 Ultra"]["bw_gbs"] / BW) + "%"
fill["ap_m5max_tg"], fill["ap_m3u_bw"], fill["ap_m3u_tg"] = f(A["M5 Max"]["q4_tg"], 1), f(A["M3 Ultra"]["bw_gbs"]), f(A["M3 Ultra"]["q4_tg"], 1)
fill["ap_m1_tg"] = f(A["M1"]["q4_tg"], 1)
fill["ap_m1_bw"] = f(A["M1"]["bw_gbs"])
fill["ap_oldu_hi"] = f(max(A[c]["eff"] for c in ("M1 Ultra", "M2 Ultra", "M3 Ultra")))   # the older Ultras' best share, %
M2N = AP["m2_ultra_newer_build"]
fill["ap_m2u_old"], fill["ap_m2u_new"] = f(A["M2 Ultra"]["q4_tg"], 2), f(M2N["q4_tg"], 2)
fill["ap_m2u_x"] = f(M2N["q4_tg"] / A["M2 Ultra"]["q4_tg"], 2)
fill["ap_m2u_new_eff"] = f(100 * M2N["q4_tg"] / (M2N["bw_gbs"] / AQ4))
fill["ap_desk_gpu_eff"] = f(geff["Q4_K_M"])
fill["ap_all_hi"] = f(max(max(effs), ceff["Q4_K_M"], geff["Q4_K_M"]))     # every one-user point on the page, desk included
fill["ap_desk_below"] = f(100 * (1 - AQ4 / rd["Q4_K_M"]))                  # the desk's own ceiling under the Mac file's line, %
fill["ap_m45_tg_x"] = f(A["M5 Max"]["q4_tg"] / A["M4 Max"]["q4_tg"], 2)
fill["ap_m45_bw_x"] = f(A["M5 Max"]["bw_gbs"] / A["M4 Max"]["bw_gbs"], 2)
fill["ap_m5max_eff"], fill["ap_m3u_eff"] = f(A["M5 Max"]["eff"]), f(A["M3 Ultra"]["eff"])
fill["ap_m1max_tg"], fill["ap_m3max_tg"] = f(A["M1 Max"]["q4_tg"], 1), f(A["M3 Max"]["q4_tg"], 1)
m5 = A["M5 Max"]
fill["ap_m5max_bw"] = f(m5["bw_gbs"])
fill["ap_m5max_f16"], fill["ap_m5max_q8"], fill["ap_m5max_q4"] = f(m5["f16_tg"], 1), f(m5["q8_tg"], 1), f(m5["q4_tg"], 1)
fill["ap_m5max_r1"], fill["ap_m5max_r2"] = f(m5["q8_tg"] / m5["f16_tg"], 2), f(m5["q4_tg"] / m5["q8_tg"], 2)
pp4 = AP["q4_pp512"]
fill["ap_m4max_pp"], fill["ap_m5max_pp"] = f(pp4["M4 Max"]), f(pp4["M5 Max"])
fill["ap_pp_ratio"] = f(pp4["M5 Max"] / pp4["M4 Max"], 1)
fill["ap_bw_ratio"] = f(A["M5 Max"]["bw_gbs"] / A["M4 Max"]["bw_gbs"], 2)
c4p = 273 / rd["Q4_K_M"]
fill["ap_m4p_ceil"] = f(c4p, 1)
fill["ap_m4p_pred"] = f(c4p * round(mid) / 100)
fill["ap_400_tps"] = f(1200 / 400)        # Apple: M5 Ultra Mac Studio, "1.2TB/s", up to 512 GB (newsroom, 25 August 2026)
PH = 3e9 * 2 / 8 / GB
fill["ph_gb"] = f(PH, 2)
fill["ph_ratio"] = f(rd["Q4_K_M"] / PH)
data["ap"] = {"rows": [{"chip": r["chip"], "bw": r["bw_gbs"], "tg": r["q4_tg"]} for r in ap], "gb": AQ4,
              "desk": [{"name": "desk CPU", "bw": CBW, "tg": ctg["Q4_K_M"], "gb": rd["Q4_K_M"]},
                       {"name": "RTX 5090", "bw": BW, "tg": gtg["Q4_K_M"], "gb": rd["Q4_K_M"]}]}

# ---- summary: which is which
ww = [
    ("Bytes a decode step reads, 4-bit file", f"{fill['rd_q4']} GB", "the multiplied tensors (sections 2 and 3); the input table is looked up, not read"),
    ("The 4-bit file on disk", f"{fill['q4_file_gb']} GB", "the same plus the input table and the {0} MB header".format(fill["gg_hdr_mb"])),
    ("Its weights on the card (llama-server)", f"{fill['srv_model_mib']} MiB = {f(m_model * MIB / GB, 2)} GB", "the bytes a step reads: the input table stays in system memory"),
    ("The card's memory, llama-server", f"{fill['srv_sum_gib']} GiB by its log; {f(S['nvidia_smi_used_mib'] / 1024, 2)} GiB by nvidia-smi", f"weights, KV cache, work space; nvidia-smi's extra is the {fill['srv_unacc_mib']} MiB the log's end-of-run breakdown calls unaccounted (likely the CUDA context)"),
    ("The CPU's bandwidth", f"{fill['cpu_bw']} GB/s", f"the read test, 8 threads; llama.cpp's 4-bit decode reaches {fill['cpu_eff_gbs']}"),
    ("The card's bandwidth", f"{fill['bw']} GB/s", f"measured by the hardware course (datasheet: 1,792); llama.cpp's 4-bit decode reaches {fill['gpu_eff_gbs']}"),
    ("One user, 4-bit file, card", f"{fill['gpu_tg_q4']} tokens/s ({fill['gpu_ms_q4']} ms)", f"llama-bench; llama-server {fill['srv_tpot']} ms, Ollama {fill['ol_tpot']} ms"),
    ("One user, 4-bit file, CPU", f"{fill['cpu_tg_q4']} tokens/s", f"llama-bench, 8 threads, 128 tokens; the thread sweep (64 tokens): {f(thr[8], 2)}; the offload sweep's -ngl 0: {fill['sw0_tg']}; llama-server {fill['srv_cpu_tpot']} ms a token"),
    ("All layers on the card, offload sweep", f"{fill['sw99_tg']} tokens/s", f"the sweep's own run; section 4's: {fill['gpu_tg_q4']}"),
    ("The card's memory, all layers", f"{fill['mem_all_gb']} GB (llama-bench, nvidia-smi)", f"a small KV cache; llama-server's 32,768-token cache makes it {fill['srv_sum_gb']} GB by its log"),
]
fill["ww_rows"] = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c_}</td></tr>" for a, b, c_ in ww)

# ---- figure data
data["puz"] = [{"label": "CPU, bf16", "v": ctg["bf16"], "k": "cpu"}, {"label": "CPU, Q8_0", "v": ctg["Q8_0"], "k": "cpu"},
               {"label": "CPU, Q4_K_M", "v": ctg["Q4_K_M"], "k": "cpu"},
               {"label": f"split, -ngl {H}, Q4_K_M", "v": sw[H]["avg_ts"], "k": "split"},
               {"label": "RTX 5090, Q4_K_M", "v": gtg["Q4_K_M"], "k": "gpu"}]
data["layout"] = {"hdr": q4["header_bytes"], "tok": q4["tokenizer_bytes"], "file": q4["file_bytes"],
                  "parts": [{"name": t["name"], "type": t["type"], "bytes": t["bytes"]} for t in q4["table"][:3]]}
data["q8"] = {"orig": o32, "deq": B8["deq32"], "codes": B8["codes32"], "d": B8["d"]}
data["q4"] = {"orig": B4["orig256"], "deq": B4["deq256"], "subs": B4["subblocks"], "d": B4["d"], "dmin": B4["dmin"],
              "hex": B4["bytes144_hex"]}
data["mix"] = [{"type": k_, "gb": v["bytes"] / GB, "n": v["tensors"]} for k_, v in mix.items()]
data["bw"] = {"rows": [{"file": k_, "gb": rd[k_], "cceil": cceil[k_], "cpu": ctg[k_], "gceil": gceil[k_], "gpu": gtg[k_]} for k_ in FILES],
              "cbw": CBW, "gbw": BW, "thr": [{"t": t, "v": thr[t]} for t in sorted(thr)], "thr_ceil": CBW / rd["Q4_K_M"]}

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"fill": fill}, open(os.path.join(SRC, "out", "l9.json"), "w"), indent=1)
open(os.path.join(SRC, "parts", "22_js_l9_data.js"), "w").write(
    "// written by src/code/l9_numbers.py from src/runs/ and src/inputs/: do not edit\nwindow.L9=" + json.dumps(data) + ";\n")
print(len(fill), "keys")
