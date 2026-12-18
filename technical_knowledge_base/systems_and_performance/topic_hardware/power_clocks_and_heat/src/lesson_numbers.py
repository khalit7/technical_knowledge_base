"""lesson_numbers.py: every number lesson 7 quotes, from this page's runs (runs/l7_*.json), the course world's numbers
(../../src/world/numbers.json, runs/) and lesson 5's zeros run (read only), plus the published figures below with their sources.
Writes parts/22_js_l7_data.js (window.L7, the figures' data) and out/l7_numbers.json (for check/check_numbers.py).
Run by build.sh; python3 -B lesson_numbers.py.
"""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
WORLD = os.path.abspath(os.path.join(HERE, "../../src/world"))
L5 = os.path.abspath(os.path.join(HERE, "../../number_formats_in_silicon/src/runs"))


def r(x, n=0):
    """Half-up rounding on the decimal string (stable across Python versions)."""
    q = Decimal(1).scaleb(-n)
    v = Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)
    return int(v) if n == 0 else float(v)


def load(p):
    return json.load(open(p))


data = load(os.path.join(RUNS, "l7_data.json"))
duty = load(os.path.join(RUNS, "l7_duty.json"))
idle = load(os.path.join(RUNS, "l7_idle.json"))
warm = load(os.path.join(RUNS, "l7_warm.json"))
lim = load(os.path.join(RUNS, "l7_limit.json"))
tok = load(os.path.join(RUNS, "l7_tokens.json"))
cnt = load(os.path.join(RUNS, "l7_counters.json"))["counters"]
wn = load(os.path.join(WORLD, "numbers.json"))
wmat = load(os.path.join(WORLD, "runs", "matmul.json"))
z5 = load(os.path.join(L5, "l5_zeros.json"))["zeros"]
s5 = load(os.path.join(L5, "l5_formats.json"))["sustained"]

L = {}

# ---- section 1: data and power (bf16 8192 matmul, 8 s, last 4 s)
NAMES = {"zeros": "all zeros", "ones": "all ones", "signs": "+1 or -1 at random", "random_0.1": "random, 10% nonzero",
         "random_0.25": "random, 25% nonzero", "random_0.5": "random, 50% nonzero", "random_0.75": "random, 75% nonzero",
         "random": "random (normal)"}
rows = []
for x in data["rows"]:
    rows.append({"key": x["data"], "name": NAMES[x["data"]], "w": r(x["power_w_median"]), "mhz": r(x["sm_mhz_median"]),
                 "tflops": r(x["tflops"], 1), "capped": x["fraction_sw_power_cap"] >= 0.5, "temp": x["temp_c_max"],
                 "tf_per_ghz": r(x["tflops"] / x["sm_mhz_median"] * 1000, 1)})
L["data"] = rows
per = [x["tflops"] / x["sm_mhz_median"] for x in data["rows"]]
L["data_tf_per_ghz_range"] = [r(min(per) * 1000, 1), r(max(per) * 1000, 1)]
dz = next(x for x in rows if x["key"] == "zeros"); dr = next(x for x in rows if x["key"] == "random")
L["zeros_over_random_speed_pct"] = r((dz["tflops"] / dr["tflops"] - 1) * 100)
L["zeros_over_random_clock_pct"] = r((dz["mhz"] / dr["mhz"] - 1) * 100)

# world fp32 and bf16 at the cap (lessons 1 and 2's puzzle), the world's eager decode and its batch-1 power run
m32, m16 = wn["matmul"]["fp32"]["8192"], wn["matmul"]["bf16"]["8192"]
jt = wn["power"]["joules_per_token"]
L["world"] = {"bf16_mhz": r(m16["sm_mhz"]), "bf16_w": r(m16["power_w"]), "bf16_tflops": m16["value"],
              "fp32_mhz": r(m32["sm_mhz"]), "fp32_w": r(m32["power_w"]), "fp32_tflops": r(m32["value"], 1),
              "b1_graph_mj": r(jt[0]["value"]), "b1_graph_w": r(jt[0]["power_w"]), "eager_mj": r(jt[2]["value"]), "eager_w": r(jt[2]["power_w"]),
              "idle_world_w": wn["power"]["idle_w"]["value"]}
L["l5_sus"] = {k: {"mhz": r(v["sm_mhz_median"]), "w": r(v["power_w_median"]), "tflops": r(v["tflops"], 1), "pj": r(v["pj_per_flop"], 1),
                    "capped": "sw_power_cap" in v["throttle_reasons"], "s": r(v["seconds"])} for k, v in s5.items() if k in ("fp32", "bf16", "tf32", "fp16")}
L["l5_zeros"] = {k: {"mhz": r(v["sm_mhz_median"]), "w": r(v["power_w_median"]), "tflops": r(v["tflops"], 1),
                     "capped": "sw_power_cap" in v["throttle_reasons"]} for k, v in z5.items()}
L["l5_fp32_over_bf16_pj"] = r(s5["fp32"]["pj_per_flop"] / s5["bf16"]["pj_per_flop"], 1)
L["l5_fp32_zeros"] = {"mhz": r(z5["fp32"]["sm_mhz_median"]), "w": r(z5["fp32"]["power_w_median"]), "tflops": r(z5["fp32"]["tflops"], 1),
                      "capped": "sw_power_cap" in z5["fp32"]["throttle_reasons"]}

# ---- section 2: idle and static power (l7_idle: 2 s of matmul then 25 s idle; l7_warm: zeros matmul 60 s)
tr = idle["trace"]  # t, mhz, w, inst, temp, reasons, mem, fan
we = idle["work_end_s"]
def win(t0, t1, col):
    v = sorted(x[col] for x in tr if t0 <= x[0] <= t1 and x[col] is not None)
    return v[len(v) // 2] if v else None
ready = [x for x in tr if x[0] > we + 0.5 and x[1] >= 2900]
mid = [x for x in tr if x[0] > we + 0.5 and 2500 <= x[1] < 2600]
deep = [x for x in tr if x[1] < 300]
med = lambda xs, c: sorted(x[c] for x in xs)[len(xs) // 2]
L["idle"] = {"ready_w": r(med(ready, 3)), "ready_mhz": med(ready, 1), "ready_s": r(max(x[0] for x in ready) - min(x[0] for x in ready), 1),
             "mid_w": r(med(mid, 3), 1), "mid_mhz": med(mid, 1), "mid_s": r(max(x[0] for x in mid) - min(x[0] for x in mid)),
             "deep_w": r(idle["last_3s"]["power_w_median"], 1), "deep_mhz": idle["last_3s"]["sm_mhz_median"],
             "deep_mem_mhz": deep[-1][6], "work_mem_mhz": tr[0][6], "fan_after": tr[-1][7], "deep_temp": idle["last_3s"]["temp_c_max"]}
# trace for the figure: every sample, compact [t, mhz, w(board reading), inst]
L["idle_trace"] = [[r(x[0], 2), x[1], r(x[2], 1), r(x[3], 1) if x[3] is not None else None, x[4], x[7], x[5]] for x in tr]
L["idle_work_end"] = r(we, 2)
# the start of the work: first sample at the cap, the fast reading's peak
start = [x for x in tr if x[0] <= we]
L["start"] = {"first_mhz": start[0][1], "first_w": r(start[0][2]), "inst_peak": r(max(x[3] for x in start if x[3] is not None)),
              "settle_mhz": start[-1][1], "settle_w": r(start[-1][2], 1)}
t_settle = next(x[0] for x in start if x[1] == start[-1][1])
L["start"]["settle_after_s"] = r(t_settle - 1.0, 1)  # the trace starts 1 s before the work

wt = warm["trace"]
fan30 = [x for x in wt if x[7] == 30 and x[1] == 2932 and x[0] > 3]
L["warm"] = {"start_w": r(warm["first_5s"]["power_w_median"], 1), "start_temp": warm["first_5s"]["temp_c_min"],
             "end_w": r(warm["last_5s"]["power_w_median"], 1), "end_temp": warm["last_5s"]["temp_c_max"],
             "end_mhz": warm["last_5s"]["sm_mhz_median"], "start_mhz": warm["first_5s"]["sm_mhz_median"],
             "fan_start": wt[0][7], "fan_end": wt[-1][7],
             "fan30_w0": r(fan30[0][2], 1), "fan30_t0": fan30[0][4], "fan30_w1": r(fan30[-1][2], 1), "fan30_t1": fan30[-1][4],
             "fan30_s": r(fan30[-1][0] - fan30[0][0]), "step_temp": next(x[4] for x in wt if x[1] < 2932 and x[0] > 3),
             "step_t": r(next(x[0] for x in wt if x[1] < 2932 and x[0] > 3)), "tflops": r(warm["tflops_last_5s"], 1),
             "max_temp": max(x[4] for x in wt)}
L["warm_trace"] = [[r(x[0], 1), x[1], r(x[2], 1), x[4], x[7]] for x in wt[::5]]

# ---- section 3: power against clock for the same work (duty cycle, energy accounting)
GAP = L["idle"]["ready_w"]
pts = []
for x in duty["rows"]:
    b = x["busy_fraction"]; a = x["all"]
    lo = (a["power_w_median"] - (1 - b) * 110) / b
    hi = (a["power_w_median"] - (1 - b) * 60) / b
    mid_ = (a["power_w_median"] - (1 - b) * GAP) / b
    pts.append({"duty": x["duty_target"], "busy": r(b, 3), "mhz": a["sm_mhz_median"], "avg_w": r(a["power_w_median"], 1),
                "burst_w": r(mid_), "burst_w_lo": r(lo), "burst_w_hi": r(hi), "capped_frac": a["fraction_sw_power_cap"],
                "temp": a["temp_c_max"]})
L["duty_all"] = pts
use = [p for p in pts if p["duty"] >= 0.8]
L["duty"] = use
f0, p0 = use[0]["mhz"], use[0]["burst_w"]
ks = [math.log(p["burst_w"] / p0) / math.log(p["mhz"] / f0) for p in use[1:]]
L["k_each"] = [r(k, 1) for k in ks]
# least-squares slope of log P on log f through the three points
xs = [math.log(p["mhz"]) for p in use]; ys = [math.log(p["burst_w"]) for p in use]
mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
k = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
L["k_fit"] = r(k, 2)
top = use[-1]
def _kpair(i, gap):  # k from the 100% run to run i, burst powers unrounded, pause power gap
    rows = duty["rows"]; b0, bi = rows[0], rows[i]
    P = lambda x: (x["all"]["power_w_median"] - (1 - x["busy_fraction"]) * gap) / x["busy_fraction"]
    return math.log(P(bi) / P(b0)) / math.log(bi["all"]["sm_mhz_median"] / b0["all"]["sm_mhz_median"])
L["k_range"] = sorted([r(_kpair(2, 110), 1), r(_kpair(2, 60), 1)])
L["k90_range"] = sorted([r(_kpair(1, 110), 1), r(_kpair(1, 60), 1)])
L["k_exact"] = [round(_kpair(2, 110), 3), round(_kpair(2, 60), 3), round(_kpair(1, 110), 3), round(_kpair(1, 60), 3)]
L["vf"] = {"clock_pct": r((top["mhz"] / f0 - 1) * 100, 1), "power_pct": r((top["burst_w"] / p0 - 1) * 100),
           "dyn0": r(p0 - GAP), "dyn1": r(top["burst_w"] - GAP),
           "dyn_pct": r(((top["burst_w"] - GAP) / (p0 - GAP) - 1) * 100),
           "v_pct": r((math.sqrt(((top["burst_w"] - GAP) / (p0 - GAP)) / (top["mhz"] / f0)) - 1) * 100),
           "gap_w": GAP, "clock_steps_mhz": 7.5, "max_bin": cnt["supported_graphics_mhz"]["max"], "nvml_max": 3105}

# ---- section 5: what a cap costs (the same duty run: 100% busy at the limit against 80% busy, burst rates by CUDA events)
d1 = next(x for x in duty["rows"] if x["duty_target"] == 1.0); d8 = next(x for x in duty["rows"] if x["duty_target"] == 0.8)
tfpm = dr["tflops"] / dr["mhz"]
L["tf_per_mhz"] = tfpm
cap = {"hi_w": top["burst_w"], "hi_mhz": top["mhz"], "hi_tflops": r(d8["burst_tflops"], 1),
       "lo_w": use[0]["burst_w"], "lo_mhz": use[0]["mhz"], "lo_tflops": r(d1["burst_tflops"], 1)}
cap["watts_pct"] = r((1 - cap["lo_w"] / cap["hi_w"]) * 100)
cap["clock_pct"] = r((1 - cap["lo_mhz"] / cap["hi_mhz"]) * 100)
cap["speed_pct"] = r((1 - d1["burst_tflops"] / d8["burst_tflops"]) * 100)
cap["pj_hi"] = r(top["burst_w"] / d8["burst_tflops"], 2)
cap["pj_lo"] = r(use[0]["burst_w"] / d1["burst_tflops"], 2)
cap["pj_pct"] = r((1 - (use[0]["burst_w"] / d1["burst_tflops"]) / (top["burst_w"] / d8["burst_tflops"])) * 100)
cap["burst_ms"] = [r(d8["burst_ms_median"], 1), r(d1["burst_ms_median"], 1)]
L["cap"] = cap
# section 4's one table: the three points with their burst speed and energy per FLOP
_db = {x["duty_target"]: x for x in duty["rows"]}
L["vf_rows"] = [{"busy": u["busy"], "mhz": u["mhz"], "burst_w": u["burst_w"], "tflops": r(_db[u["duty"]]["burst_tflops"], 1),
                 "pj": r(u["burst_w"] / _db[u["duty"]]["burst_tflops"], 2),
                 "tf_per_ghz": r(_db[u["duty"]]["burst_tflops"] / u["mhz"] * 1000, 1)} for u in use]
L["vf_pj_up_pct"] = r((L["vf_rows"][-1]["burst_w"] / _db[0.8]["burst_tflops"]) / (L["vf_rows"][0]["burst_w"] / _db[1.0]["burst_tflops"]) * 100 - 100)
# Zhao's 175 W cap on an A100 (NVIDIA rates 250 to 400 W) read on the model's curve: clock ~ P^(1/k), energy per FLOP ~ P/f
L["zhao_cut_pct"] = [r((1 - 175 / 250) * 100), r((1 - 175 / 400) * 100)]
L["zhao_curve_slow_pct"] = [r((1 - (175 / w) ** (1 / 2.7)) * 100) for w in (250, 400)]  # k as stated on the page
L["zhao_curve_energy_pct"] = [r((1 - (175 / w) / (175 / w) ** (1 / 2.7)) * 100) for w in (250, 400)]
# how much of the H100's lower pJ per FLOP its lower clock explains on the bench's curve (energy per FLOP ~ clock^(k-1))
L["h100_clock_factor"] = r((1830 / dr["mhz"]) ** (2.7 - 1), 2)  # 1.83 GHz from lesson 2
# why the board's k is under 3: the ready power does not scale with the clock; the rest alone
L["k_less_ready"] = r(math.log((top["burst_w"] - GAP) / (p0 - GAP)) / math.log(top["mhz"] / f0), 1)
L["duty_burst"] = [{"duty": x["duty_target"], "tflops": r(x["burst_tflops"], 1), "ms": r(x["burst_ms_median"], 1),
                    "tf_per_ghz": r(x["burst_tflops"] / x["inside_bursts"]["sm_mhz_median"] * 1000, 1)} for x in duty["rows"]]

# ---- section 4: the power limit, the second limit (l7_limit) and the counters
L["limit"] = [{"run": x["run"], "w": r(x["power_w_median"]), "inst_max": r(x["inst_w_max"]), "mhz": x["sm_mhz_median"],
               "capped": x["fraction_sw_power_cap"] >= 0.5} for x in lim["rows"]]
L["counters"] = {"capped_h": r(cnt["sw_power_cap_us"] / 3.6e9, 1), "thermal_s": (cnt["sw_thermal_us"] or 0) + (cnt["hw_thermal_us"] or 0),
                 "brake_s": cnt["hw_power_brake_us"], "thr": cnt["temperature_thresholds_c"], "limit_range": cnt["power_limit_range_w"]}

# ---- section 7: energy per token (l7_tokens: 10 s runs, last 4 s)
FLOP_TOK = {"qwen0.5b": 2 * 494_032_768, "qwen7b": 2 * 7_615_616_512}
tk = []
for x in tok["rows"]:
    tk.append({"model": x["model"], "batch": x["batch"], "mode": "prefill" if "prefill" in x["mode"] else "decode",
               "tps": r(x["tokens_per_s"]), "w": r(x["power_w"], 1), "mj": r(x["joules_per_token"] * 1e3, 2 if x["joules_per_token"] < 0.1 else 1),
               "mhz": x["steady"]["sm_mhz_median"], "capped": "sw_power_cap" in x["steady"]["reasons"],
               "pj_per_flop": r(x["joules_per_token"] / FLOP_TOK[x["model"]] * 1e12)})
L["tokens"] = tk
g = lambda m, b, mode: next(x for x in tk if x["model"] == m and x["batch"] == b and x["mode"] == mode)
L["tok_ratio_1_256"] = r(g("qwen0.5b", 1, "decode")["mj"] / g("qwen0.5b", 256, "decode")["mj"])
L["tok_ratio_dec_pre"] = r(g("qwen0.5b", 1, "decode")["mj"] / g("qwen0.5b", 64, "prefill")["mj"])
L["matmul_pj"] = r(600 / dr["tflops"], 2)
# voltage range: the ready power was read at 44 to 45 C, the duty runs at 67 C; extra leakage at section 2's W per degree
_rdy_t = sorted(x[4] for x in ready)[len(ready) // 2]
_wpc = (L["warm"]["fan30_w1"] - L["warm"]["fan30_w0"]) / (L["warm"]["fan30_t1"] - L["warm"]["fan30_t0"])
_hot = GAP + _wpc * (top["temp"] - _rdy_t)
L["vf"]["ready_temp"] = _rdy_t; L["vf"]["duty_temp"] = top["temp"]; L["vf"]["w_per_c"] = r(_wpc, 1); L["vf"]["hot_gap_w"] = r(_hot)
L["vf"]["v_pct_hot"] = r((math.sqrt(((top["burst_w"] - _hot) / (p0 - _hot)) / (top["mhz"] / f0)) - 1) * 100, 1)
L["vf"]["v_pct_none"] = r((math.sqrt((top["burst_w"] / p0) / (top["mhz"] / f0)) - 1) * 100, 1)
L["b1_ready_share_pct"] = r(L["idle"]["ready_w"] / g("qwen0.5b", 1, "decode")["w"] * 100)
# the token's watts against lesson 6's FLOPs per token and lesson 3's DRAM energy per byte (both read only)
l6 = load(os.path.abspath(os.path.join(HERE, "../../performance_math/src/out/l6.json")))
l3 = load(os.path.abspath(os.path.join(HERE, "../../memory_technology/src/out/l3_numbers.json")))
b1 = g("qwen0.5b", 1, "decode")
L["b1_gflop_l6"] = r(l6["decode_gflop"]["value"], 3)
L["b1_pj_l6"] = r(b1["mj"] * 1e-3 / (l6["decode_gflop"]["value"] * 1e9) * 1e12)
WB = 2 * 494_032_768  # bytes of bf16 weights read once a step (tied table read once)
L["tok_wbytes_mb"] = r(WB / 1e6)
L["l3_pj_less_idle"] = l3["energy"]["pj_less_run_idle"]["dram"]; L["l3_idle_w"] = l3["energy"]["idle_w_run"]
L["tok_gbps"] = r(WB * b1["tps"] / 1e9)
L["tok_dram_w"] = r(WB * b1["tps"] * L["l3_pj_less_idle"] * 1e-12)  # the weights' bytes at lesson 3's DRAM cost less its idle
L["tok_rest_w"] = r(b1["w"] - L["idle"]["ready_w"] - L["tok_dram_w"])
l0 = load(os.path.abspath(os.path.join(HERE, "../../src/lesson0/out/l0.json")))
b7 = g("qwen7b", 1, "decode")
L["tok7_gbps"] = r(l0["q7_total_gb"]["value"] * b7["tps"])  # lesson 0's 14.15 GB a step x the run's steps a second
L["tok7_dram_w"] = r(L["tok7_gbps"] * 1e9 * L["l3_pj_less_idle"] * 1e-12)
L["tok7_gap_w"] = r(b7["w"] - b1["w"])
L["tok7_gap_dram_pct"] = r((L["tok7_dram_w"] - L["tok_dram_w"]) / (b7["w"] - b1["w"]) * 100)
L["l3_dram_gbps"] = l3["energy"]["dram"]["gbps"]; L["l3_dram_w"] = l3["energy"]["dram"]["w"]  # lesson 3 DRAM stream

# ---- published (dated) per-chip watts and dense bf16 peaks; pJ per FLOP = W / FLOP/s
PUB = [
    {"chip": "H100 SXM", "w": 700, "label": "up to 700 W", "bf16_tf": 989.5,
     "src": "NVIDIA H100 page (dense = half the listed sparse 1,979); NVIDIA Blackwell Ultra blog, 22 Aug 2025, Table 2"},
    {"chip": "MI300X", "w": 750, "label": "750 W total board power", "bf16_tf": 1307.4, "src": "AMD MI300X data sheet"},
    {"chip": "B200 in GB200 NVL72", "w": 1200, "label": "up to 1,200 W", "bf16_tf": 2500,
     "src": "NVIDIA blog 22 Aug 2025, Table 2 (Blackwell); GB200 NVL72 page, 180 PFLOP/s dense bf16 / 72"},
    {"chip": "B300 in GB300 NVL72", "w": 1400, "label": "up to 1,400 W", "bf16_tf": 2500,
     "src": "NVIDIA blog 22 Aug 2025, Table 2 (Blackwell Ultra); GB300 NVL72 page, 360 PFLOP/s sparse bf16 = 180 dense / 72"},
    {"chip": "RTX 5090 (the bench)", "w": 575, "label": "575 W TGP (GPU 0's board allows 600)", "bf16_tf": 209.5,
     "src": "NVIDIA RTX Blackwell whitepaper, Appendix A (bf16 with FP32 accumulate, dense, at 2,407 MHz)"},
]
for p in PUB:
    p["pj"] = r(p["w"] / (p["bf16_tf"] * 1e12) * 1e12, 2)
L["pub"] = PUB
h100 = PUB[0]["pj"]
L["b300_vs_h100_pct"] = r((1 - PUB[3]["pj"] / h100) * 100)
L["b200_vs_h100_pct"] = r((1 - PUB[2]["pj"] / h100) * 100)

# ---- Advanced A4: watts and dense bf16 per chip by year (the earlier Power, cooling and reliability page's table, checked 2026-12-18)
GEN = [  # name, year, stated power W, dense bf16 TFLOP/s, kind of power figure
    ["TPU v2", 2017, 280, 46, "TDP"], ["TPU v3", 2018, 450, 123, "TDP"], ["A100 SXM", 2020, 400, 312, "max"],
    ["TPU v4", 2020, 192, 275, "measured max"], ["H100 SXM", 2022, 700, 989.5, "max"], ["MI300X", 2023, 750, 1307.4, "TBP"],
    ["B200 (GB200)", 2024, 1200, 2500, "max"], ["MI355X", 2025, 1400, 2516.6, "TBP"], ["B300 (GB300)", 2025, 1400, 2500, "max"]]
# MI455X left out: AMD lists 5 PFLOP/s dense bf16 (10.1 with sparsity) but publishes no board power (checked 2026-12-18)
L["gen"] = [{"chip": g[0], "year": g[1], "w": g[2], "tf": g[3], "kind": g[4], "pj": r(g[2] / g[3], 2)} for g in GEN]
L["fp4_b300_pj"] = r(1400 / 15000, 3)

os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
json.dump(L, open(os.path.join(HERE, "out", "l7_numbers.json"), "w"), indent=1)
s = "// written by src/lesson_numbers.py from this page's runs, the course world and the published figures in it; do not edit by hand\nwindow.L7=" + json.dumps(L, separators=(",", ":")) + ";\n"
open(os.path.join(HERE, "parts", "22_js_l7_data.js"), "w").write(s)
print(json.dumps({k: v for k, v in L.items() if not k.endswith("trace") and k not in ("duty_all",)}, indent=0)[:6000])
