"""lesson_numbers.py: every number lesson 8 quotes, from this page's runs (src/runs/) and the course world's numbers.json.

  python3 -B lesson_numbers.py      (build.sh runs it)
Writes out/lesson_numbers.json (the numbers, with where each comes from) and parts/22_js_l8_data.js (window.L8, the figures' data).
Exact decimals (Decimal, half-up) for every printed number, so a rebuild on another Python prints the same digits.
Fits: t = alpha + n / beta (the alpha-beta model) by least squares on the relative error, so small and large messages count alike.
"""
import json, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
WORLD = os.path.join(HERE, "../../src/world")
L = lambda n: json.load(open(os.path.join(RUNS, n + ".json")))
WN = json.load(open(os.path.join(WORLD, "numbers.json")))


def r(x, d=1):
    q = Decimal(1).scaleb(-d) if d > 0 else Decimal(1)
    return float(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


def med(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def fit(points):
    """points [(bytes, seconds)] -> (alpha s, beta bytes/s) minimising sum(((alpha + n/beta) - t) / t)^2."""
    # rows (1/t, n/t), target 1: normal equations of a 2-parameter linear least squares
    a11 = a12 = a22 = b1 = b2 = 0.0
    for n, t in points:
        u, v = 1 / t, n / t
        a11 += u * u; a12 += u * v; a22 += v * v; b1 += u; b2 += v
    det = a11 * a22 - a12 * a12
    al = (b1 * a22 - b2 * a12) / det
    g = (a11 * b2 - a12 * b1) / det
    worst = max(abs((al + n * g) - t) / t for n, t in points)
    return al, 1 / g, worst


link = L("l8_link")
out, data = {}, {}

# 1. PCIe
raw_x8 = 32e9 * 8 / 8 * 128 / 130 / 1e9
raw_x16 = 32e9 * 16 / 8 * 128 / 130 / 1e9
out["pcie"] = {"gen": link["link"]["0"]["gen_current"], "width": link["link"]["0"]["width_current"], "width_max": link["link"]["0"]["width_max"],
               "gen1": link["link"]["1"]["gen_current"], "width1": link["link"]["1"]["width_current"],
               "raw_x8_gbps": r(raw_x8, 2), "raw_x16_gbps": r(raw_x16, 1), "peer": link["peer_access"],
               "topo_m": link.get("topo_m")}


def row(rows, pinned, n):
    for x in rows:
        if x["pinned"] == pinned and x["n"] == n:
            return x


G = 2 ** 30
h1 = row(link["h2d"], True, G); d1 = row(link["d2h"], True, G); hp = row(link["h2d"], False, G); dp = row(link["d2h"], False, G)
out["copy"] = {"h2d_pinned_gbps": r(h1["gbps_median"], 2), "d2h_pinned_gbps": r(d1["gbps_median"], 2),
               "h2d_pageable_gbps": r(hp["gbps_median"], 2), "d2h_pageable_gbps": r(dp["gbps_median"], 2),
               "h2d_pinned_frac_raw": r(100 * h1["gbps_median"] / raw_x8, 0),
               "h2d_pinned_1gib_ms": r(h1["us_median"] / 1e3, 1), "h2d_pageable_1gib_ms": r(hp["us_median"] / 1e3, 1),
               "pageable_over_pinned": r(hp["gbps_median"] / h1["gbps_median"] * 100, 0),
               "h2d_pinned_spread": r(h1["s_per_call"]["spread"] * 100, 1), "h2d_pageable_spread": r(hp["s_per_call"]["spread"] * 100, 1),
               "gpu1_h2d_pinned_gbps": r(link["gpu1"]["h2d_pinned_1gib"]["gbps_median"], 2),
               "gpu1_d2h_pinned_gbps": r(link["gpu1"]["d2h_pinned_1gib"]["gbps_median"], 2),
               "small_16b_us": r(link["small"]["gpu_side"]["us_median"], 2),
               "small_16b_round_trip_us": r(link["small"]["round_trip_s"]["median"] * 1e6, 2),
               "telemetry": {k: h1["telemetry"].get(k) for k in ("sm_mhz_median", "power_w_median", "power_source")}}
for n in (4096, 65536, 1 << 20):
    a, b = row(link["h2d"], True, n), row(link["h2d"], False, n)
    out["copy"][f"h2d_{n}_pinned_us"] = r(a["us_median"], 2); out["copy"][f"h2d_{n}_pageable_us"] = r(b["us_median"], 2)
    out["copy"][f"h2d_{n}_pinned_gbps"] = r(a["gbps_median"], 1); out["copy"][f"h2d_{n}_pageable_gbps"] = r(b["gbps_median"], 1)
data["copy"] = {d: {("pinned" if p else "pageable"): [[x["n"], r(x["us_median"], 3), r(x["gbps_median"], 3)] for x in link[d] if x["pinned"] == p]
                    for p in (True, False)} for d in ("h2d", "d2h")}

# 3. alpha-beta on the pinned copies
pts = [(x["n"], x["s_per_call"]["median"]) for x in link["h2d"] if x["pinned"]]
al, be, worst = fit(pts)
out["ab_copy"] = {"alpha_us": r(al * 1e6, 2), "beta_gbps": r(be / 1e9, 1), "n_half_kb": r(al * be / 1e3, 0), "worst_rel_err_pct": r(worst * 100, 0),
                  "token_1792_us": r((al + 1792 / be) * 1e6, 2), "grads_ms": r((al + 988065536 / be) * 1e3, 1)}
for n in (65536, 4194304):
    x = row(link["h2d"], True, n)
    out["ab_copy"][f"pred_{n}_us"] = r((al + n / be) * 1e6, 1); out["ab_copy"][f"meas_{n}_us"] = r(x["us_median"], 1)
fl = med([x["s_per_call"]["median"] for x in link["h2d"] if x["pinned"] and x["n"] <= 16384])
bt = h1["gbps_median"] * 1e9
out["ab_copy"].update({"alpha_read_us": r(fl * 1e6, 2), "beta_read_gbps": r(bt / 1e9, 1), "n_half_read_kb": r(fl * bt / 1e3, 0),
                       "read_token_1792_us": r((fl + 1792 / bt) * 1e6, 2), "read_grads_ms": r((fl + 988065536 / bt) * 1e3, 1),
                       "read_pred_4194304_us": r((fl + 4194304 / bt) * 1e6, 1), "read_pred_65536_us": r((fl + 65536 / bt) * 1e6, 1),
                       "read_pred_65536_gbps": r(65536 / (fl + 65536 / bt) / 1e9, 1),
                       "read_pred_1mib_us": r((fl + 2 ** 20 / bt) * 1e6, 1), "meas_1mib_us": r(row(link["h2d"], True, 2 ** 20)["us_median"], 1),
                       "token_alpha_share": r(100 * fl / (fl + 1792 / bt), 0)})
data["ab_copy"] = {"alpha": fl, "beta": bt, "alpha_fit": al, "beta_fit": be}

# 4. peer-to-peer and the four-copy test
p2p = {x["n"]: x for x in link["p2p"]}
out["p2p"] = {"g0g1_1gib_gbps": r(p2p[G]["gbps_median"], 1), "g0g1_1mib_gbps": r(p2p[1 << 20]["gbps_median"], 1),
              "g0g1_64kib_us": r(p2p[65536]["us_median"], 1), "g0g1_1gib_ms": r(p2p[G]["us_median"] / 1e3, 1),
              "g0g1_spread": r(p2p[G]["s_per_call"]["spread"] * 100, 1)}
data["p2p"] = [[x["n"], r(x["us_median"], 2), r(x["gbps_median"], 3)] for x in link["p2p"]]
c = link["concurrent"]
out["conc"] = {k: {"each": r(v["gbps_each_median"], 1), "total": r(v["gbps_total_median"], 1), "n": len(v["copies"]),
                   "spread": r(v["s_per_round"]["spread"] * 100, 1)} for k, v in c.items()}
data["conc"] = [[k, len(v["copies"]), r(v["gbps_each_median"], 2), r(v["gbps_total_median"], 2)] for k, v in c.items()]

# 5, 6. collectives
# the main collective run is "warm" (review round 1): both GPUs spun up before each size; "default", "rep2", "rep3" and the
# protocol variants ran without spin-up (GPU 0 logged 195 MHz, its idle clock, up to 64 MiB in default and rep2)
cd = L("l8_coll_warm")
cn = L("l8_coll_default")
PL = lambda rows: med([x["busbw_gbps"] for x in rows if 16 * 2 ** 20 <= x["bytes"] <= G])
AL = lambda rows: med([x["algbw_gbps"] for x in rows if 16 * 2 ** 20 <= x["bytes"] <= G])
FL = lambda rows: med([x["us_median"] for x in rows if x["bytes"] <= 16384])
out["coll"] = {}
for op in ("all_reduce", "all_gather", "reduce_scatter", "broadcast"):
    rows = cd[op]; big = [x for x in rows if x["bytes"] == G][0]
    out["coll"][op] = {"busbw_plateau": r(PL(rows), 1), "algbw_plateau": r(AL(rows), 1), "floor_us": r(FL(rows), 1),
                       "at_1gib_ms": r(big["us_median"] / 1e3, 1), "at_1gib_algbw": r(big["algbw_gbps"], 1), "at_1gib_busbw": r(big["busbw_gbps"], 1)}
data["coll"] = {op: [[x["bytes"], r(x["us_median"], 2), r(x["algbw_gbps"], 3), r(x["busbw_gbps"], 3)] for x in cd[op]] for op in ("all_reduce", "all_gather", "reduce_scatter", "broadcast")}
ar = cd["all_reduce"]
al2, be2, worst2 = fit([(x["bytes"], x["s_per_call"]["median"]) for x in ar])
out["ab_coll"] = {"alpha_us": r(al2 * 1e6, 1), "beta_gbps": r(be2 / 1e9, 1), "n_half_kb": r(al2 * be2 / 1e3, 0), "worst_rel_err_pct": r(worst2 * 100, 0),
                  "token_1792_meas_us": r(cd["all_reduce_bf16_extra"][0]["us_median"], 1), "tok64_meas_us": r(cd["all_reduce_bf16_extra"][1]["us_median"], 1),
                  "grads_pred_ms": r((al2 + 988065536 / be2) * 1e3, 1)}
mid = [x for x in ar if x["bytes"] == 262144][0]
out["ab_coll"]["pred_262144_us"] = r((al2 + 262144 / be2) * 1e6, 1); out["ab_coll"]["meas_262144_us"] = r(mid["us_median"], 1)
fl2 = med([x["s_per_call"]["median"] for x in ar if x["bytes"] <= 16384]); bt2 = PL(ar) * 1e9
out["ab_coll"].update({"alpha_read_us": r(fl2 * 1e6, 1), "beta_read_gbps": r(bt2 / 1e9, 1), "n_half_read_kb": r(r(fl2 * 1e6, 1) * r(bt2 / 1e9, 1), 0),
                       "read_pred_262144_us": r((fl2 + 262144 / bt2) * 1e6, 1), "read_pred_65536_us": r((fl2 + 65536 / bt2) * 1e6, 1),
                       "read_grads_ms": r((r(fl2 * 1e6, 1) / 1e6 + 988065536 / (r(bt2 / 1e9, 1) * 1e9)) * 1e3, 1), "read_pred_1gib_ms": r((fl2 + 2 ** 30 / bt2) * 1e3, 1)})
data["ab_coll"] = {"alpha": fl2, "beta": bt2, "alpha_fit": al2, "beta_fit": be2}
reps = {t: L("l8_coll_" + t)["all_reduce"] for t in ("default", "rep2", "rep3")}   # without spin-up
out["coll_reps"] = {t: r([x for x in v if x["bytes"] == G][0]["busbw_gbps"], 1) for t, v in reps.items()}   # busbw at 1 GiB
out["coll_reps"]["min"] = min(out["coll_reps"].values()); out["coll_reps"]["max"] = max(out["coll_reps"].values())
out["coll_reps"]["floor_min"] = r(min(FL(v) for v in reps.values()), 1); out["coll_reps"]["floor_max"] = r(max(FL(v) for v in reps.values()), 1)
out["coll_world"] = {"busbw_plateau": WN["nccl"]["all_reduce"]["busbw_plateau_gbps"]["value"], "floor_us": WN["nccl"]["all_reduce"]["latency_floor_us"]["value"]}
var = {}
for t in ("ce", "simple", "ll"):
    v = L("l8_coll_" + t)["all_reduce"]
    var[t] = {"busbw_plateau": r(PL(v), 1), "floor_us": r(FL(v), 1), "at_1mib_us": r([x for x in v if x["bytes"] == 1 << 20][0]["us_median"], 1),
              "at_64kib_us": r([x for x in v if x["bytes"] == 65536][0]["us_median"], 1)}
an = cn["all_reduce"]   # like with like: the protocol variants ran without spin-up, as "default" did
var["default"] = {"busbw_plateau": r(PL(an), 1), "floor_us": r(FL(an), 1),
                  "at_1mib_us": r([x for x in an if x["bytes"] == 1 << 20][0]["us_median"], 1), "at_64kib_us": r([x for x in an if x["bytes"] == 65536][0]["us_median"], 1)}
out["coll_nospin_1gib_ms"] = r([x for x in an if x["bytes"] == G][0]["us_median"] / 1e3, 1)
out["proto"] = var
data["proto"] = {t: [[x["bytes"], r(x["us_median"], 2)] for x in L("l8_coll_" + t)["all_reduce"]] for t in ("simple", "ll")}
ch = json.load(open(os.path.join(RUNS, "l8_nccl_choice.json")))
arc = [x for x in ch["rows"] if x["op"] == "AllReduce"]
out["choice"] = {"ll_max_bytes": max(x["bytes"] for x in arc if x["proto"] == "LL"), "simple_min_bytes": min(x["bytes"] for x in arc if x["proto"] == "SIMPLE"),
                 "algos": sorted({x["algo"] for x in ch["rows"]}), "channels_max": max(x["channels"] for x in ch["rows"])}

# 7. what the wire costs a step
dd = L("l8_ddp")
out["ddp"] = {"grad_bytes": dd["grad_bytes"], "params": dd["params"], "grad_ar_ms": r(dd["grad_allreduce"]["s_per_call"]["median"] * 1e3, 1),
              "grad_ar_gbps": r(dd["grad_allreduce"]["algbw_gbps"], 1), "rows": []}
for x in dd["rows"]:
    lo, dp_, se = x["local"]["s_per_step"]["median"], x["ddp"]["s_per_step"]["median"], x["serial"]["s_per_step"]["median"]
    tg = x["tokens_per_gpu"]; tel = x["ddp"]["telemetry_gpu0"] or {}
    out["ddp"]["rows"].append({"batch": x["batch"], "tokens_per_gpu": tg, "local_ms": r(lo * 1e3, 1), "ddp_ms": r(dp_ * 1e3, 1), "serial_ms": r(se * 1e3, 1),
                               "wire_ms": r((dp_ - lo) * 1e3, 1), "tps_one": r(tg / lo, -1), "tps_two": r(2 * tg / dp_, -1),
                               "speedup": r((2 * tg / dp_) / (tg / lo), 2), "spread_ddp": r(x["ddp"]["s_per_step"]["spread"] * 100, 1),
                               "mhz": (x["local"]["telemetry_gpu0"] or {}).get("sm_mhz_median"), "w": (x["local"]["telemetry_gpu0"] or {}).get("power_w_median"),
                               "ddp_mhz": tel.get("sm_mhz_median"), "ddp_w": tel.get("power_w_median"), "peak_gib": r(x["peak_mem_gib"], 1)})
for t in ("conn32", "noview"):
    v = L("l8_ddp_" + t)
    out["ddp"][t] = [{"batch": x["batch"], "local_ms": r(x["local"]["s_per_step"]["median"] * 1e3, 1), "ddp_ms": r(x["ddp"]["s_per_step"]["median"] * 1e3, 1),
                      "serial_ms": r(x["serial"]["s_per_step"]["median"] * 1e3, 1)} for x in v["rows"]]
tr = L("l8_ddp_trace")
out["trace"] = {k: r(v, 1) if isinstance(v, float) else v for k, v in tr["accounting_ms"].items()}
out["trace"]["first_nccl_ms"] = r([k for k in tr["nccl_kernels"] if k["end_ms"] - k["start_ms"] > 0.1][0]["start_ms"], 1)
out["trace"]["allreduce_kernels"] = sum("AllReduce" in k["name"] for k in tr["nccl_kernels"])
out["trace"]["broadcast_kernels"] = sum("Broadcast" in k["name"] for k in tr["nccl_kernels"])
out["trace"]["last_nccl_ms"] = r(tr["nccl_kernels"][-1]["end_ms"] - tr["nccl_kernels"][-1]["start_ms"], 1)
data["trace"] = {"bins": tr["busy_per_ms_bin"], "nccl": [[k["start_ms"], k["end_ms"]] for k in tr["nccl_kernels"]]}
ov = L("l8_overlap_warm")
ov0 = L("l8_overlap")
out["overlap_nospin_allreduce"] = r(ov0["allreduce"]["s"]["median"] * 1e3, 1)
out["overlap"] = {k: r(ov[k]["s"]["median"] * 1e3, 1) for k in ("allreduce", "matmuls", "both", "both_matmuls_first", "allreduce_in_buckets")}
out["overlap"]["buckets"] = ov["buckets"]
out["overlap"]["allreduce_gbps"] = r(988065536 / ov["allreduce"]["s"]["median"] / 1e9, 1)
# tensor parallel decode of the token, calculated from the measured small all-reduce
tok = WN["token_qwen0_5b"]
out["tp"] = {"layers": 24, "allreduces": 48, "each_us": out["ab_coll"]["token_1792_meas_us"],
             "total_ms": r(48 * out["ab_coll"]["token_1792_meas_us"] / 1e3, 2)}
# training at 4,096 tokens per GPU: each all-reduce carries every token's activations (896 x 2 bytes), modelled with section 5's printed figures
tpb = 4096 * 1792
out["tp"].update({"train_bytes_mb": r(tpb / 1e6, 1), "train_bench_ms": r(48 * (out["ab_coll"]["alpha_read_us"] / 1e6 + tpb / (out["ab_coll"]["beta_read_gbps"] * 1e9)) * 1e3, 0),
                  "train_h100_ms": r(48 * tpb / 450e9 * 1e3, 1)})
# the traced step's timeline and its buckets
nk = [k for k in tr["nccl_kernels"] if "AllReduce" in k["name"]]
emb = 151936 * 896 * 2
out["trace"].update({"backward_end_ms": r(tr["compute"]["last_end_ms"], 1), "last_start_ms": r(nk[-1]["start_ms"], 1), "last_end_ms": r(nk[-1]["end_ms"], 1),
                     "emb_mb": r(emb / 1e6, 0), "other_buckets": len(nk) - 1, "other_mb": r((988065536 - emb) / 1e6, 0),
                     "other_avg_mb": r((988065536 - emb) / (len(nk) - 1) / 1e6, 0), "emb_gbps": r(emb / ((nk[-1]["end_ms"] - nk[-1]["start_ms"]) / 1e3) / 1e9, 1),
                     "nccl_over_alone_pct": r((tr["accounting_ms"]["nccl_union"] / out["overlap"]["allreduce"] - 1) * 100, 0),
                     "naive_buckets": r(988065536 / 25 / 2 ** 20, 0)})

# published (the world's published.json, read 2026-12-18) and calculated comparisons
out["pub"] = {"h100_nvlink_each_way": 450, "b200_nvlink_each_way": 900}
grads = 988065536
for p_ in (2, 8):
    out["pub"][f"h100_ring_{p_}_ms"] = r(2 * (p_ - 1) / p_ * grads / 450e9 * 1e3, 1)
out["pub"]["bench_over_h100_2"] = r(out["overlap"]["allreduce"] / out["pub"]["h100_ring_2_ms"], 0)
out["world"] = {"graph_ms": tok["batch1_graph_ms"]["value"] if "batch1_graph_ms" in tok else 2.40, "dram_gbps": 1684, "bf16_tflops": 220.7}
out["ratio_dram_over_allreduce"] = r(1684 / out["coll"]["all_reduce"]["busbw_plateau"], 0)
out["ring8_bytes_gb"] = r(2 * 7 / 8 * grads / 1e9, 2)
# published runs reach 76 to 81% of NVLink each way (Bekman, ML Engineering): the ideal times at those shares
for p_ in (2, 8):
    ideal = 2 * (p_ - 1) / p_ * grads / 450e9 * 1e3
    out["pub"][f"h100_ring_{p_}_ms_at81"] = r(ideal / 0.81, 1)
    out["pub"][f"h100_ring_{p_}_ms_at76"] = r(ideal / 0.76, 1)
out["pub"]["h100_over_bench_exchange"] = r(450 / out["coll"]["all_reduce"]["busbw_plateau"], 0)
out["pub"]["b200_over_bench_exchange"] = r(900 / out["coll"]["all_reduce"]["busbw_plateau"], 0)
out["pub"]["h100_compute_est_ms"] = r(out["ddp"]["rows"][1]["local_ms"] * 220.7 / 989.5, 0)   # the bench's 95.9 ms scaled by bf16 peaks (bench measured 220.7, H100 SXM dense 989.5, published.json): an estimate
out["pub"]["h100_last_bucket_ms"] = r(L("l8_buckets")["reverse_registration"]["mb"][-1] * 1e6 / 450e9 * 1e3, 2)
out["pub"]["split_link"] = r(450 / out["copy"]["h2d_pinned_gbps"], 0)   # H100 NVLink each way against one bench link (pinned copy)
out["pub"]["split_staging"] = r(out["copy"]["h2d_pinned_gbps"] / out["coll"]["all_reduce"]["busbw_plateau"], 1)
out["p2p"]["staged_host_traffic"] = r(2 * out["p2p"]["g0g1_1gib_gbps"], 0)
out["host_mem_peak"] = {"ddr5_5600_2ch": r(5600e6 * 8 * 2 / 1e9, 1), "ddr5_3600_2ch": r(3600e6 * 8 * 2 / 1e9, 1)}
bk = L("l8_buckets")["reverse_registration"]["mb"]
out["buckets"] = {"n": len(bk), "first_mb": bk[0], "mid_mb": bk[1], "n_mid": len(bk) - 2, "last_mb": bk[-1], "last_extra_mb": r(bk[-1] - 151936 * 896 * 2 / 1e6, 0),
                  "last_gbps": r(bk[-1] / (tr["nccl_kernels"][-1]["end_ms"] - tr["nccl_kernels"][-1]["start_ms"]), 1)}
nk2 = [k["end_ms"] - k["start_ms"] for k in tr["nccl_kernels"] if "AllReduce" in k["name"]][1:-1]   # the 23 between the first and the last
out["buckets"]["mid_ms_min"], out["buckets"]["mid_ms_max"] = r(min(nk2), 1), r(max(nk2), 1)
out["pub"]["nvl72_bytes_gb"] = r(2 * 71 / 72 * grads / 1e9, 2)
out["pub"]["nvl72_ms"] = r(2 * 71 / 72 * grads / 900e9 * 1e3, 1)
out["pub"]["nvl72_steps"] = 2 * 71
# overlap: the trace's lower bound (the gradient sum cannot start before the first bucket is ready)
tb = out["trace"]
out["overlap_bound"] = {"ms": r(max(tb["compute_union"], tb["first_nccl_ms"] + tb["nccl_union"]), 1),
                        "ms_at_flat": r(tb["first_nccl_ms"] + out["overlap"]["allreduce"], 1)}
out["overlap_bound"]["tps"] = r(2 * 4096 / (out["overlap_bound"]["ms"] / 1e3) / 100, 0) * 100
out["overlap_bound"]["speedup"] = r(out["overlap_bound"]["tps"] / out["ddp"]["rows"][1]["tps_one"], 2)
out["trace"]["idle_ms"] = r(tb["step_span"] - tb["compute_union"] - tb["nccl_union"], 1)

os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
json.dump(out, open(os.path.join(HERE, "out/lesson_numbers.json"), "w"), indent=1)
with open(os.path.join(HERE, "parts/22_js_l8_data.js"), "w") as f:
    f.write("// written by src/lesson_numbers.py from src/runs/*.json and the course world's numbers.json; do not edit by hand\n")
    f.write("window.L8=" + json.dumps({"n": out, "d": data}, separators=(",", ":")) + ";\n")
print(json.dumps(out, indent=1))
