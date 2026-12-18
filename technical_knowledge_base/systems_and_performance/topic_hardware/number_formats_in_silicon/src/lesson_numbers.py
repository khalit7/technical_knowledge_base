"""lesson_numbers.py: every number lesson 5 shows, from its runs (runs/), its CPU example (out/nvfp4_example.json), the course
world (../../src/world/numbers.json, published.json) and the whitepapers' tables (constants below, each with its source).

Writes parts/22_js_l5_data.js (window.L5, for the figures) and out/lesson_numbers.json (for check/check_embed.py).
Run by build.sh with the repo's Python (stdlib only). Rounding: decimal half-up, so the page does not change between Pythons.
"""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "../../src/world")


def r(x, d=1):
    q = Decimal(1).scaleb(-d) if d > 0 else Decimal(1)
    return float(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP)) if d > 0 else int(Decimal(repr(x)).quantize(q, rounding=ROUND_HALF_UP))


def load(p):
    return json.load(open(os.path.join(HERE, p)))


NUM = json.load(open(os.path.join(WORLD, "numbers.json")))
PUB = json.load(open(os.path.join(WORLD, "published.json")))
RUN = load("runs/l5_formats.json")
ZER = load("runs/l5_zeros.json")
DEC = load("runs/l5_decode.json")
EX = load("out/nvfp4_example.json")

SMS, BOOST = 170, 2407
# multiply-adds per SM per clock implied by a datasheet row: TFLOP/s x 1e12 / 2 / SMs / boost clock
def per_sm_clk(tflops, sms=SMS, mhz=BOOST):
    return tflops * 1e12 / 2 / sms / (mhz * 1e6)

# The formats, in the order the lesson uses. bits: stored bits per value; sig: significand bits including the hidden 1
# (int8: 8 magnitude-and-sign bits, multiplied as 8 x 8); exp: exponent bits; row: the RTX 5090 whitepaper's dense row (TFLOP/s
# at 2,407 MHz) that applies; full: the full-rate row where the whitepaper lists two (FP16 accumulate).
FMTS = [
    {"k": "fp32", "label": "fp32 (lanes)", "bits": 32, "exp": 8, "frac": 23, "sig": 24, "sums": "fp32", "row": 104.8, "unit": "lanes"},
    {"k": "tf32", "label": "tf32", "bits": 32, "exp": 8, "frac": 10, "sig": 11, "sums": "fp32", "row": 104.8, "unit": "tensor"},
    {"k": "bf16", "label": "bf16", "bits": 16, "exp": 8, "frac": 7, "sig": 8, "sums": "fp32", "row": 209.5, "full": 419.0, "unit": "tensor"},
    {"k": "fp16", "label": "fp16", "bits": 16, "exp": 5, "frac": 10, "sig": 11, "sums": "fp32", "row": 209.5, "full": 419.0, "unit": "tensor"},
    {"k": "fp16acc16", "label": "fp16, fp16 sums", "bits": 16, "exp": 5, "frac": 10, "sig": 11, "sums": "fp16", "row": 419.0, "unit": "tensor"},
    {"k": "fp8", "label": "fp8 e4m3", "bits": 8, "exp": 4, "frac": 3, "sig": 4, "sums": "fp32", "row": 419.0, "full": 838.0, "unit": "tensor"},
    {"k": "mxfp8", "label": "MXFP8", "bits": 8, "exp": 4, "frac": 3, "sig": 4, "sums": "fp32", "row": 419.0, "full": 838.0, "unit": "tensor"},
    {"k": "int8", "label": "int8", "bits": 8, "exp": 0, "frac": 7, "sig": 8, "sums": "int32", "row": 838.0, "unit": "tensor"},
    {"k": "nvfp4", "label": "NVFP4", "bits": 4, "exp": 2, "frac": 1, "sig": 2, "sums": "fp32", "row": 1676.0, "unit": "tensor"},
]
W5 = NUM["matmul"]  # the course world's 5-repeat runs, for the agreement check
for f in FMTS:
    s, z = RUN["sustained"][f["k"]], ZER["zeros"][f["k"]]
    f["tflops"] = r(s["tflops"], 1)
    f["mhz"] = r(s["sm_mhz_median"], 0)
    f["w"] = r(s["power_w_median"], 0)
    f["pj"] = r(s["pj_per_flop"], 2)
    f["ma"] = r(s["multiply_adds_per_sm_per_clock"], 0)
    f["ma_exact"] = s["multiply_adds_per_sm_per_clock"]
    f["row_ma"] = r(per_sm_clk(f["row"]), 0)
    if "full" in f:
        f["full_ma"] = r(per_sm_clk(f["full"]), 0)
    f["frac_row"] = r(s["multiply_adds_per_sm_per_clock"] / per_sm_clk(f["full"] if "full" in f and f["k"] in ("fp8", "mxfp8") else f["row"]) * 100, 0)
    f["z_tflops"], f["z_mhz"], f["z_w"] = r(z["tflops"], 1), r(z["sm_mhz_median"], 0), r(z["power_w_median"], 0)
    f["z_ma"] = r(z["multiply_adds_per_sm_per_clock"], 0)
    f["z_capped"] = "sw_power_cap" in (z.get("throttle_reasons") or [])
    rr = RUN["rate"][f["k"]]
    f["kernel"] = next((k for k in rr["kernels"] if "gemm" in k or "mma" in k), rr["kernels"][-1])[:120]
    f["rate_tflops"], f["rate_mhz"] = r(rr["tflops_median"], 1), r(rr["telemetry"]["sm_mhz_median"], 0)
    f["s_mhz_min"], f["s_mhz_max"] = r(s["sm_mhz_min"], 0), r(s["sm_mhz_max"], 0)
    wk = f["k"]
    f["world"] = r(W5[wk]["8192"]["value"], 1) if wk in W5 else None
    f["pp"] = f["sig"] * f["sig"]
    f["in_bits_per_clk"] = r(per_sm_clk(f["full"] if "full" in f else f["row"]) * f["bits"], 0)

by = {f["k"]: f for f in FMTS}

# The RTX PRO 6000 Blackwell Workstation Edition (same GB202 chip, 188 SMs, 2,617 MHz) and the Ada pair, from the
# whitepapers' appendix tables (NVIDIA RTX Blackwell PRO GPU Architecture v1.1, Table 4; NVIDIA Ada GPU Architecture v2.1,
# Appendix A and the RTX PRO paper's RTX 6000 Ada column). Dense TFLOP/s at each card's boost clock.
SHEETS = [
    {"card": "GeForce RTX 5090", "chip": "GB202", "sms": 170, "mhz": 2407, "fp16_sum16": 419.0, "fp16_sum32": 209.5, "bf16_sum32": 209.5, "fp8_sum32": 419.0, "fp4": 1676.0},
    {"card": "RTX PRO 6000 Blackwell", "chip": "GB202", "sms": 188, "mhz": 2617, "fp16_sum16": 503.8, "fp16_sum32": 503.8, "bf16_sum32": 503.8, "fp8_sum32": 1007.6, "fp4": 2015.2},
    {"card": "GeForce RTX 4090", "chip": "AD102", "sms": 128, "mhz": 2520, "fp16_sum16": 330.3, "fp16_sum32": 165.2, "bf16_sum32": 165.2, "fp8_sum32": 330.3, "fp4": None},
    {"card": "RTX 6000 Ada", "chip": "AD102", "sms": 142, "mhz": 2505, "fp16_sum16": 364.0, "fp16_sum32": 364.0, "bf16_sum32": 364.0, "fp8_sum32": 728.5, "fp4": None},
]
for c in SHEETS:
    for k in ("fp16_sum16", "fp16_sum32", "bf16_sum32", "fp8_sum32", "fp4"):
        c[k + "_ma"] = r(per_sm_clk(c[k], c["sms"], c["mhz"]), 0) if c[k] else None

# Horowitz, "Computing's energy problem", ISSCC 2014, Figure 1.1.9 (45 nm, 0.9 V), pJ per operation
HOROWITZ = {"int_add_8": 0.03, "int_add_32": 0.1, "int_mult_8": 0.2, "int_mult_32": 3.1, "fp_add_16": 0.4, "fp_add_32": 0.9,
            "fp_mult_16": 1.1, "fp_mult_32": 3.7, "instruction_total": 70, "icache": 25, "regfile": 6}

# H100 SXM per SM per clock (132 SMs; the 1.83 GHz that reproduces NVIDIA's 989.5, as lesson 2 derives)
H100 = {"tf32": 494.5, "bf16": 989.5, "fp8": 1979.0}
h100 = {k: r(per_sm_clk(v, 132, 1830), 0) for k, v in H100.items()}
h100_bits = {k: h100[k] * {"tf32": 32, "bf16": 16, "fp8": 8}[k] for k in h100}

dec = {}
for k in ("bf16_32", "fp8_32", "int8_32", "nvfp4_32", "bf16_16", "fp8_16", "nvfp4_16"):
    x = DEC["rows"][k]
    dec[k] = {"us": r(x["us_median"], 1), "mib": r(x["bytes"] / 2 ** 20, 0), "gbps": r(x["gbps_median"], 0),
              "mhz": r(x["telemetry"]["sm_mhz_median"], 0), "kernel": next((k for k in x["kernels"] if "gemm" in k or "mma" in k), x["kernels"][-1])[:100]}

ex = EX
nv = {"amax": ex["amax"], "scale_exact": ex["scale_exact"], "scale": ex["scale"], "block": ex["block_scale_e4m3"],
      "t_amax": ex["tensor_amax"], "t_scale": ex["tensor_scale"], "mx_scale": ex["mx_scale"],
      "rows": [{"v": x["value"], "q": x["over_scale"], "c": x["e2m1"], "d": x["decoded"], "mx": x["mxfp4_decoded"]} for x in ex["rows"]],
      "err_nv": r(ex["relative_rms_error"]["nvfp4"] * 100, 1), "err_mx": r(ex["relative_rms_error"]["mxfp4"] * 100, 1),
      "err_fp8": r(ex["relative_rms_error"]["fp8_e4m3"] * 100, 1), "err_nv1": r(ex["no_tensor_scale"]["error"] * 100, 1),
      "many_n": ex["many_blocks"]["weights"], "many_nv": r(ex["many_blocks"]["nvfp4"] * 100, 1), "many_mx": r(ex["many_blocks"]["mxfp4"] * 100, 1), "many_mx16": r(ex["many_blocks"]["mxfp4_blocks16"] * 100, 1),
      "strip": ex["strip"]}

fp8w = NUM["fp8"]
L5 = {
    "fmts": FMTS, "sheets": SHEETS, "horowitz": HOROWITZ, "h100": h100, "h100_bits": h100_bits, "dec": dec, "nv": nv,
    "acc": {"exact": 12845056, "fp16_max": 65504, "kept_bits": fp8w["mantissa_test"]["fp8_fraction_bits_at_least"],
            "fp8_kernel": fp8w["kernels"]["fp8_out_bf16"], "fp8_kernel_fp32out": fp8w["kernels"]["fp8_out_fp32"],
            "precision": {k: {"median": v["median"], "mean": v["mean"], "max": v["max"], "exact": r(v["exact_fraction"] * 100, 2)}
                          for k, v in fp8w["precision_test"]["errors"].items()}},
    # RTX PRO 6000 Blackwell tf32 dense row (RTX Blackwell PRO v1.1, Table 4), the row the RTX 5090's tf32 128 is half of
    "pro_tf32": {"tflops": 251.9, "ma": r(per_sm_clk(251.9, 188, 2617), 0)},
    "ratios": {
        "prec_fp16_over_fp32_sums": r(fp8w["precision_test"]["errors"]["fp16_matmul_fp16_accumulate_out_fp16"]["median"] / fp8w["precision_test"]["errors"]["fp16_matmul_fp32_accumulate_out_fp16"]["median"], 2),
        "fp32_to_nvfp4": r(by["nvfp4"]["tflops"] / by["fp32"]["tflops"], 1),
        "fp16_sum16_over_sum32_ma": r(by["fp16acc16"]["ma_exact"] / by["fp16"]["ma_exact"], 2),
        "fp16_sum16_over_sum32_tflops": r(by["fp16acc16"]["tflops"] / by["fp16"]["tflops"], 2),
        "fp8_over_row_ma": r(by["fp8"]["ma"] / by["fp8"]["row_ma"], 2), "mxfp8_over_row_ma": r(by["mxfp8"]["ma"] / by["mxfp8"]["row_ma"], 2),
        "pp_fp32_over_bf16": r(by["fp32"]["pp"] / by["bf16"]["pp"], 0), "pp_bf16_over_fp8": r(by["bf16"]["pp"] / by["fp8"]["pp"], 0),
        "horowitz_mult_8_32": r(HOROWITZ["int_mult_32"] / HOROWITZ["int_mult_8"], 1), "horowitz_add_8_32": r(HOROWITZ["int_add_32"] / HOROWITZ["int_add_8"], 1),
        "horowitz_fmult": r(HOROWITZ["fp_mult_32"] / HOROWITZ["fp_mult_16"], 1),
        "pj_fp32_over_bf16": r(by["fp32"]["pj"] / by["bf16"]["pj"], 1), "pj_bf16_over_fp8": r(by["bf16"]["pj"] / by["fp8"]["pj"], 1),
        "pj_fp8_over_nvfp4": r(by["fp8"]["pj"] / by["nvfp4"]["pj"], 1),
        "dec_bf16_over_fp8": r(dec["bf16_32"]["us"] / dec["fp8_32"]["us"], 2), "dec_fp8_over_nvfp4": r(dec["fp8_32"]["us"] / dec["nvfp4_32"]["us"], 2),
        "dec_bf16_over_nvfp4": r(dec["bf16_32"]["us"] / dec["nvfp4_32"]["us"], 1),
        "nvfp4_over_fp8": r(by["nvfp4"]["tflops"] / by["fp8"]["tflops"], 2), "fp8_over_bf16": r(by["fp8"]["tflops"] / by["bf16"]["tflops"], 2),
        "bf16_over_fp32": r(by["bf16"]["tflops"] / by["fp32"]["tflops"], 2),
        "fp8_frac_full": r(by["fp8"]["ma"] / by["fp8"]["full_ma"] * 100, 0), "mxfp8_frac_full": r(by["mxfp8"]["ma"] / by["mxfp8"]["full_ma"] * 100, 0),
        "nvfp4_frac": r(by["nvfp4"]["ma"] / by["nvfp4"]["row_ma"] * 100, 0),
    },
    "published": {"h100_bf16": 989.5, "h100_fp8": 1979, "b200_bf16": 2250, "b200_fp8": 4500, "b200_fp4": 9000,
                  "b300_fp4": 13500, "b300_fp64": 1.25, "b200_fp64": 37, "rubin_bf16": 4000, "rubin_fp8": 17500, "rubin_fp4_dense": 35000,
                  "v5p_bf16": PUB["tpu_v5p"]["bf16_tflops"], "v5p_fp8": PUB["tpu_v5p"]["fp8_tflops"],
                  "ironwood_bf16": PUB["ironwood"]["bf16_tflops"], "ironwood_fp8": PUB["ironwood"]["fp8_tflops"],
                  "nvl72_nvfp4_dense_pf": PUB["gb200_nvl72"]["nvfp4_dense_pflops"], "nvl72_fp8_dense_pf": PUB["gb200_nvl72"]["fp8_dense_pflops"],
                  "nvl72_bf16_dense_pf": PUB["gb200_nvl72"]["bf16_dense_pflops"], "b200_tbps": PUB["b200"]["memory_bandwidth_tbps"],
                  "mi355x_fp8_pf": PUB["mi355x"]["fp8_dense_pflops"], "mi355x_fp4_pf": PUB["mi355x"]["fp4_dense_pflops"]},
}
# the 7B guest's weights read once per step, at the world's measured DRAM read rate (calculated, not measured)
T7 = NUM["token_qwen7b"]; BW = NUM["memory"]["dram_read_gbps"]["value"]
WR = T7["weight_bytes_read_per_step"]["value"]
L5["seven"] = {"weight_gb": r(WR / 1e9, 2), "floor_ms": T7["decode"]["1"]["floor_ms"]["value"],
               "graph_ms": T7["decode"]["1"]["graph_ms"]["value"], "bw": BW,
               "bf16_ms": r(WR / BW / 1e6, 2), "fp8_ms": r(WR / 2 / BW / 1e6, 2),
               "nvfp4_ms": r(WR * 4.5 / 16 / BW / 1e6, 2), "nvfp4_gb": r(WR * 4.5 / 16 / 1e9, 2)}
# the ridge per format on the bench: measured 4 s rate / measured DRAM read rate (the world's canonical ridge is 220.7 / 1,684 = 131)
L5["ridge"] = {k: r(by[k]["tflops"] * 1e12 / (BW * 1e9), 0) for k in ("bf16", "fp8", "nvfp4")}
# the batch (rows) at which a weight-reading matmul crosses that ridge: 2B FLOPs per weight / bytes per weight = ridge
L5["ridge_batch"] = {k: r(by[k]["tflops"] * 1e12 / (BW * 1e9) * b / 2, 0) for k, b in (("bf16", 2), ("fp8", 1), ("nvfp4", 4.5 / 8))}
L5["x18"] = {"ma": r(by["nvfp4"]["ma_exact"] / by["fp32"]["ma_exact"], 1), "clock": r(by["nvfp4"]["mhz"] / by["fp32"]["mhz"], 2),
             "share": r((by["nvfp4"]["ma_exact"] / 2048) / (by["fp32"]["ma_exact"] / 128), 2)}
# a 70B-weight model's weights read once per token on a B200 (calculated): bytes / bandwidth
L5["published"]["b200_70b_bf16_ms"] = r(70e9 * 2 / 8e12 * 1e3, 2)
L5["published"]["b200_70b_fp8_ms"] = r(70e9 * 1 / 8e12 * 1e3, 2)
L5["published"]["b200_70b_nvfp4_ms"] = r(70e9 * 4.5 / 8 / 8e12 * 1e3, 2)

os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
with open(os.path.join(HERE, "out/lesson_numbers.json"), "w") as fh:
    json.dump(L5, fh, indent=1)
with open(os.path.join(HERE, "parts/22_js_l5_data.js"), "w") as fh:
    fh.write("// written by src/lesson_numbers.py from runs/, out/nvfp4_example.json and the course world; do not edit by hand\n")
    fh.write("window.L5=" + json.dumps(L5, separators=(",", ":")) + ";\n")
if __name__ == "__main__":
    for f in FMTS:
        print(f"{f['k']:10s} {f['tflops']:7.1f} {f['mhz']} MHz {f['w']} W {f['pj']} pJ | MA {f['ma']} row {f['row_ma']} full {f.get('full_ma')} frac {f['frac_row']}% | zeros {f['z_ma']} at {f['z_mhz']} {f['z_w']} W capped={f['z_capped']} | world {f['world']} | pp {f['pp']} bits/clk {f['in_bits_per_clk']}")
    print(json.dumps(L5["ratios"]))
    for c in SHEETS:
        print(c["card"], {k: c[k] for k in c if k.endswith("_ma")})
    print("h100", h100, h100_bits)
    print(dec)
    print(L5["seven"], L5["ridge"], L5["ridge_batch"], L5["x18"])
