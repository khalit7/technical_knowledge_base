"""Every number the page prints, and the figures' data, from their sources (run by src/build.sh):
  this page's runs           src/runs/l6_*.json (l6_runs.py) and l6_flame.json, l6_co_fig.json (l6_analyse.py)
  the course world           src/world/numbers.json (canonical runs: request, knee, cache)
  the inference course       its world's numbers.json (vllm.sweep: Qwen2.5-7B on one RTX 5090, 512 in, 256 out)
  prices                     hardware lesson 13's src/sizing.py (PRICE, RunPod, read 2026-12-18) and the course root's
                             the_map_and_the_numbers/src/num/num_data.json (m7i.xlarge, Vantage, read 2026-10-04)
  Wikipedia                  src/inputs/wiki_hourly.json (fetch_peaks.py, fetched 2026-10-04)
Writes src/out/l6.json ({"tokens": {...}}, filled into the page as @NAME@) and src/parts/22_js_l6_data.js (window.L6).
The capacity plan's arithmetic is here (plan()); the planner widget repeats it in the page from the same inputs."""
import json, statistics
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
RUNS = os.path.join(SRC, "runs")
COURSE = os.path.normpath(os.path.join(SRC, "../.."))
KB = os.path.normpath(os.path.join(COURSE, "../.."))
WORLD = json.load(open(os.path.join(COURSE, "src/world/numbers.json")))
WORLD = WORLD.get("numbers", WORLD)
INF = json.load(open(os.path.join(KB, "systems_and_performance/topic_inference_and_serving/src/world/numbers.json")))
INF = INF.get("numbers", INF)
# inference lesson 5 (Scheduling and latency): open-loop Poisson runs of the same engine, judged against p99 first token <= 500 ms
# and p99 time per output token <= 30 ms; its goodput peak (all replies good) is the plan's per-GPU rate
L5 = json.load(open(os.path.join(KB, "systems_and_performance/topic_inference_and_serving/scheduling_and_latency/src/out/l5.json")))
L5_OP = next(p for p in L5["open"] if p["rate"] == 12)
assert L5_OP["good_share"]["median"] == 1.0 and L5["target"] == {"ttft_ms": 500.0, "tpot_ms": 30.0}
L5_NEXT = next(p for p in L5["open"] if p["rate"] == 14)
HW = open(os.path.join(KB, "systems_and_performance/topic_hardware/choosing_and_sizing/src/sizing.py")).read()
PRICE = json.loads(re.search(r"^PRICE = (\{.*\})$", HW, re.M).group(1).replace("'", '"'))
ROOTNUM = json.load(open(os.path.join(COURSE, "the_map_and_the_numbers/src/num/num_data.json")))
M7I = next(p["v"] for p in ROOTNUM["prices"] if p["lab"].startswith("m7i.xlarge"))
WIKI = json.load(open(os.path.join(SRC, "inputs/wiki_hourly.json")))

T = {}


def w(k):
    v = WORLD[k]
    return v["value"] if isinstance(v, dict) else v


def inf(k):
    return INF[k]["value"]


def run(name):
    p = os.path.join(RUNS, f"l6_{name}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def med(x):
    return x["median"] if isinstance(x, dict) else x


def f(v, d=1):
    """Format with thousands separators and d decimals (d=0: integer)."""
    return f"{v:,.{d}f}"


def ms(v):
    """A latency for the page: 3 significant figures, at most one decimal above 10 ms, none above 100."""
    if v >= 100:
        return f(v, 0)
    if v >= 10:
        return f(v, 1)
    return f(v, 2) if v < 1 else f(v, 1)


def pct(x, d=0):
    return f"{100 * x:.{d}f}%"


L6 = {}

# ------------------------------------------------------------------ section 1: coordinated omission
co = run("co")
if co:
    S = co["summary"]
    T["CO_CL_P50"] = ms(med(S["closed_from_send_ms_p50"]))
    T["CO_CL_P99"] = ms(med(S["closed_from_send_ms_p99"]))
    T["CO_CLC_P50"] = ms(med(S["closed_from_due_ms_p50"]))
    T["CO_CLC_P99"] = ms(med(S["closed_from_due_ms_p99"]))
    T["CO_OP_P50"] = ms(med(S["open_from_due_ms_p50"]))
    T["CO_OPS_P50"] = ms(med(S["open_from_send_ms_p50"]))   # the open reads timed from their send
    T["CO_OP_P99"] = ms(med(S["open_from_due_ms_p99"]))
    T["CO_K6V_P50"] = ms(med(S["k6vus_reported_med"]))
    T["CO_K6V_P99"] = ms(med(S["k6vus_reported_p(99)"]))
    T["CO_K6R_P50"] = ms(med(S["k6rate_reported_med"]))
    T["CO_K6R_P99"] = ms(med(S["k6rate_reported_p(99)"]))
    T["CO_K6R_DROP"] = f(med(S["k6rate_dropped"]), 0)
    T["CO_K6V_RATE"] = f(med(S["k6vus_rate"]), 1)
    T["CO_RATIO"] = f(med(S["open_from_due_ms_p99"]) / med(S["closed_from_send_ms_p99"]), 0)
    T["CO_LAG99"] = ms(sorted(r["open"]["send_lag_ms"]["p99"] for r in co["repeats"])[1])
    fig = json.load(open(os.path.join(RUNS, "l6_co_fig.json")))
    c = fig["counts"]
    T["CO_CL_SLOW"] = f(sorted(c["closed"]["send_over_500ms"])[1], 0)
    T["CO_OP_SHARE500"] = pct(sorted(a / b for a, b in zip(c["open"]["due_over_500ms"], c["open"]["due_n"]))[1], 1)
    L6["co"] = {k: fig[k] for k in ("closed_send", "closed_due", "open_due", "stalls_s", "stall_ms")}

# ------------------------------------------------------------------ section 2: the step test
st = run("step")
TARGET_P99 = 50.0
if st:
    S = st["summary"]
    cap = med(S["capacity_rps"])
    pts = []
    for p in st["repeats"][0]["points"]:
        u = p["share"]
        pts.append({"u": u, "offered": med(S[f"{u}_rate_offered"]), "achieved": med(S[f"{u}_rate_achieved"]),
                    "p50": med(S[f"{u}_med"]), "p99": med(S[f"{u}_p(99)"]), "dropped": med(S[f"{u}_dropped"]),
                    "vus": med(S[f"{u}_vus_peak"])})
    L6["step"] = {"capacity": cap, "points": pts, "target": TARGET_P99,
                  "poisson": [[u, w(f"knee.poisson_{u}_p99_ms")] for u in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.0)]}
    T["ST_CAP"] = f(cap, 1)
    ok = [p for p in pts if p["p99"] <= TARGET_P99 and p["dropped"] == 0]
    best = max(ok, key=lambda p: p["achieved"]) if ok else None
    T["ST_TARGET"] = f(TARGET_P99, 0)
    if best:
        T["ST_USABLE"] = f(best["achieved"], 0)
        T["ST_USABLE_PCT"] = pct(best["u"])
    for p in pts:
        key = str(int(round(p["u"] * 100)))
        T[f"ST_{key}_ACH"] = f(p["achieved"], 1)
        T[f"ST_{key}_OFF"] = f(p["offered"], 0)
        T[f"ST_{key}_P50"] = ms(p["p50"])
        T[f"ST_{key}_P99"] = ms(p["p99"])
        T[f"ST_{key}_DROP"] = f(p["dropped"], 0)
        T[f"ST_{key}_VUS"] = f(p["vus"], 0)
    p110 = [p for r in st["repeats"] for p in r["points"] if p["share"] == 1.1]   # the 110% step: VUs created, starts dropped
    T["ST_110_VMAX"] = f(statistics.median(p["vus_max"] for p in p110), 0)
    T["ST_110_DUE"] = f(statistics.median(p["iterations"] + p["dropped_iterations"] for p in p110), 0)
    T["ST_110_DROPPCT"] = pct(statistics.median(p["dropped_iterations"] / (p["iterations"] + p["dropped_iterations"]) for p in p110), 1)
    T["ST_ROWS"] = "".join(
        f'<tr><td>{pct(p["u"])}</td><td class="n">{f(p["offered"], 0)}</td><td class="n">{f(p["achieved"], 1)}</td>'
        f'<td class="n">{ms(p["p50"])} ms</td><td class="n">{ms(p["p99"])} ms</td><td class="n">{f(p["vus"], 0)}</td>'
        f'<td class="n">{f(p["dropped"], 0)}</td></tr>' for p in pts)
    # Little's law check at 90%: requests in flight = rate x mean time
    p90 = next(p for p in st["repeats"][0]["points"] if p["share"] == 0.9)
    T["ST_LL_N"] = f(med(S["0.9_rate_achieved"]) * med(S["0.9_avg"]) / 1000, 1)
    T["ST_90_AVG"] = ms(med(S["0.9_avg"]))
    T["ST_90_ACH"] = f(med(S["0.9_rate_achieved"]), 1)

# ------------------------------------------------------------------ section 3: profile and fix
pr, fx = run("prof"), run("fix")
fl = json.load(open(os.path.join(RUNS, "l6_flame.json")))
g, gv = fl["as_is"]["groups"], fl["variant"]["groups"]
asis, var = med(fx["summary"]["as_is"]), med(fx["summary"]["variant"])
T["PR_RPS"] = f(asis, 0)
T["PR_US"] = f(1e6 / asis, 0)
T["PR_SAMPLES"] = f(fl["as_is"]["samples"], 0)
T["PR_HANDLER"] = pct(g["handler"])
T["PR_HANDLERF"] = f(g["handler"], 2)
T["PR_HMAX"] = f(1 / (1 - g["handler"]), 2)
T["PR_HANDLERV"] = pct(gv["handler"])
T["PR_PARAMS"] = pct(g["params"])
T["PR_SER"] = pct(g["serialize"])
T["PR_SERF"] = f(g["serialize"], 3)
T["PR_HTTPIN"] = pct(g["http_in"])
T["PR_HTTPOUT"] = pct(g["http_out"])
T["FX_ASIS"] = f(asis, 0)
T["FX_VAR"] = f(var, 0)
T["FX_GAIN"] = pct(var / asis - 1)
T["FX_RATIO"] = f(var / asis, 2)
# render runs only inside Response.__init__ (raw stacks), so it is not added again
removed = sum(g[k] - gv[k] for k in ("serialize", "resp_init"))
T["FX_REMOVED"] = pct(removed)
T["FX_REMOVEDF"] = f(removed, 3)
T["FX_RM_REST"] = f(100 * (g["resp_init"] - gv["resp_init"]), 0)
T["FX_RM_SER"], T["FX_RM_RENDER"], T["FX_RM_INIT"] = pct(g["serialize"] - gv["serialize"], 1), f(100 * (g["render"] - gv["render"]), 1), f(100 * (g["resp_init"] - gv["resp_init"]), 1)
T["FX_MAX"] = f(1 / (1 - removed), 2)
T["FX_US_V"] = f(1e6 / var, 0)
T["FX_TIME_CUT"] = pct(1 - asis / var)   # the core time per read fell by this share
T["PR_REST"] = pct(1 - sum(g[k] for k in ("handler", "params", "serialize", "http_in", "http_out")))


def self_shares(node, acc):
    """Self time per function in the pruned tree (a cut child's samples count as its parent's own)."""
    name, v, ch = node[0], node[1], (node[2] if len(node) > 2 else [])
    acc[name] = acc.get(name, 0) + v - sum(c[1] for c in ch)
    for c in ch:
        self_shares(c, acc)
    return acc


SELF = self_shares(fl["as_is"]["tree"], {})
T["PR_ENC_SELF"] = pct(SELF["jsonable_encoder (fastapi/encoders.py)"] / fl["as_is"]["tree"][1])


def self_under(node, top, acc, inside=False):
    """Self time per function inside the boxes named top (uvicorn's response box)."""
    name, v, ch = node[0], node[1], (node[2] if len(node) > 2 else [])
    inside = inside or name == top
    if inside:
        acc[name] = acc.get(name, 0) + v - sum(c[1] for c in ch)
    for c in ch:
        self_under(c, top, acc, inside)
    return acc


SEND = self_under(fl["as_is"]["tree"], "send (uvicorn/protocols/http/h11_impl.py)", {})
T["PR_WRITE_SELF"] = pct(SEND["write (asyncio/selector_events.py)"] / fl["as_is"]["tree"][1])
T["FX_P50A"] = f(med(fx["summary"]["as_is_p50_ms"]), 2)
T["FX_P50V"] = f(med(fx["summary"]["variant_p50_ms"]), 2)
n_cpu = pr["dbwait"]["cpu"]["profile"]["samples"]
T["PW_CPU"] = f"{n_cpu} " + ("sample" if n_cpu == 1 else "samples")
T["PR_OVH"] = pct(1 - med(pr["summary"]["rps_with_pyspy_run"]) / med(pr["summary"]["rps_without_pyspy"]))
L6["flame"] = {k: {"samples": fl[k]["samples"], "tree": fl[k]["tree"]} for k in ("as_is", "variant")}
L6["fix"] = {"as_is": asis, "variant": var}

# ------------------------------------------------------------------ section 5: cache (the world's run d)
HR = [0.0, 0.5, 0.8, 0.9, 0.95, 0.99]
hit = {h: {k: w(f"cache.hit_{h}_{k}_ms") for k in ("mean", "p50", "p99")} for h in HR}
hit_cost, miss_cost = hit[0.99]["p50"], hit[0.0]["mean"]
T["CA_HIT"] = f(hit_cost, 1)
T["CA_MISS"] = f(miss_cost, 1)
T["CA_P99_90"] = f(hit[0.9]["p99"], 1)
T["CA_P99_99"] = f(hit[0.99]["p99"], 1)
T["CA_MEAN90"] = f(hit[0.9]["mean"], 2)
T["CA_MEANCALC"] = f(0.9 * hit_cost + 0.1 * miss_cost, 2)
T["CA_ROWS"] = "".join(
    f'<tr><td>{pct(h)}</td><td class="n">{f((1 - h) * 1000, 0)}</td><td class="n">{f(hit[h]["mean"], 2)} ms</td>'
    f'<td class="n">{f(hit[h]["p50"], 2)} ms</td><td class="n">{f(hit[h]["p99"], 1)} ms</td></tr>' for h in HR)
for m in ("none", "lock", "singleflight"):
    k = {"none": "NONE", "lock": "LOCK", "singleflight": "SF"}[m]
    T[f"CA_ST_{k}_Q"] = f(w(f"cache.stampede_{m}_db_queries"), 0)
    T[f"CA_ST_{k}_WALL"] = f(w(f"cache.stampede_{m}_wall_ms"), 0)
L6["cache"] = {"hit": [[h, hit[h]["mean"], hit[h]["p50"], hit[h]["p99"]] for h in HR], "hit_cost": hit_cost,
               "miss_cost": miss_cost,
               "stampede": [[m, w(f"cache.stampede_{m}_db_queries"), w(f"cache.stampede_{m}_wall_ms")]
                            for m in ("none", "lock", "singleflight")]}

# ------------------------------------------------------------------ section 6: peak factors
P = WIKI["projects"]
names = {"de.wikipedia": "German", "ja.wikipedia": "Japanese", "en.wikipedia": "English"}
T["PK_DE"] = f(P["de.wikipedia"]["peak_over_mean_daily_median"], 2)
T["PK_JA"] = f(P["ja.wikipedia"]["peak_over_mean_daily_median"], 2)
T["PK_EN"] = f(P["en.wikipedia"]["peak_over_mean_daily_median"], 2)
T["PK_EN_DMAX"] = f(P["en.wikipedia"]["peak_over_mean_daily_max"], 2)
T["PK_EN_MONTH"] = f(P["en.wikipedia"]["peak_over_mean_month"], 2)
T["PK_DE_TR"] = f(P["de.wikipedia"]["trough_over_mean_shape"], 2)
T["PK_DE_SHAPE"] = f(P["de.wikipedia"]["peak_over_mean_shape"], 2)
T["PK_DE_RATIO"] = f(P["de.wikipedia"]["trough_over_mean_shape"] / P["de.wikipedia"]["peak_over_mean_shape"], 2)
T["PK_JA_MONTH"] = f(P["ja.wikipedia"]["peak_over_mean_month"], 2)
T["PK_ROWS"] = "".join(
    f'<tr><td>{names[p]}</td><td class="n">{f(P[p]["peak_over_mean_daily_median"], 2)}</td>'
    f'<td class="n">{f(P[p]["trough_over_mean_shape"], 2)}</td><td class="n">{f(P[p]["peak_over_mean_month"], 2)}</td></tr>'
    for p in ("de.wikipedia", "ja.wikipedia", "en.wikipedia"))
L6["peak"] = {names[p]: P[p]["shape_utc"] for p in P}

# ------------------------------------------------------------------ section 7: the plan
cpu = run("cpu")
CPU_READ = med(cpu["summary"]["core_ms_per_read"]) if cpu else None
CPU_MSG = med(cpu["summary"]["core_ms_per_message"]) if cpu else None
INPUT = {"msgs_day": 10_000_000, "peak": round(P["de.wikipedia"]["peak_over_mean_daily_median"], 2), "reads_per_msg": 4,   # peak rounded as the planner slider shows it
         "target": 0.7, "zones": 3, "pool": 10, "max_conn": 200, "growth": 0.10, "lead": 6,
         "gpu_rps": L5_OP["good_req_s"]["median"],
         "gpu_price": PRICE["rtx5090"], "vcpu_price": M7I / 4, "cpu_read_ms": CPU_READ, "cpu_msg_ms": CPU_MSG}


def plan(i):
    avg = i["msgs_day"] / 86400
    peak = avg * i["peak"]
    reads = peak * i["reads_per_msg"]
    ms_per_msg = i["cpu_msg_ms"] + i["reads_per_msg"] * i["cpu_read_ms"]
    cores = peak * ms_per_msg / 1000
    n = math.ceil(cores / i["target"])
    z = i["zones"]
    nz = math.ceil(n * z / (z - 1))   # Z / (Z - 1) times the need, spread as evenly as possible: any Z - 1 zones hold at least n
    gpu_raw = peak / i["gpu_rps"]
    g = math.ceil(gpu_raw)                          # the GPUs at their measured operating point: the latency target is already in it
    gz = math.ceil(g * z / (z - 1))
    grow = (1 + i["growth"]) ** i["lead"]
    gz_g = math.ceil(math.ceil(gpu_raw * grow) * z / (z - 1))
    cost_gpu, cost_app = gz * i["gpu_price"], nz * i["vcpu_price"]
    msgs_hr = i["msgs_day"] / 24
    return dict(avg=avg, peak=peak, reads=reads, ms_per_msg=ms_per_msg, cores=cores, n=n, n15=n * z / (z - 1), nz=nz,
                gpu_raw=gpu_raw, g=g, gz=gz, grow=grow, gz_g=gz_g, cost_hr=cost_gpu + cost_app, cost_gpu=cost_gpu,
                cost_app=cost_app, cost_msg=(cost_gpu + cost_app) / msgs_hr, cost_gpu_msg=cost_gpu / msgs_hr,
                cost_app_msg=cost_app / msgs_hr, conns=nz * i["pool"], conn_copies=i["max_conn"] // i["pool"] + 1)


T["PK_AVG"] = f(INPUT["msgs_day"] / 86400, 1)
T["PK_PEAK"] = f(INPUT["msgs_day"] / 86400 * INPUT["peak"], 0)
T["PR_5090"] = f(PRICE["rtx5090"], 2)
T["PR_M7I"] = f(M7I, 4)
T["PR_VCPU"] = f(M7I / 4, 4)
T["WC_READ"] = f(w("request.closed8_rps"), 0)
T["WC_P99_70"] = f(w("knee.poisson_0.7_p99_ms"), 1)
T["WC_BURN"] = f(w("knee.capacity_rps"), 1)
T["WC_LB4"] = f(4 * w("knee.capacity_rps"), 0)
T["PL_GPU_RPS"] = f(INPUT["gpu_rps"], 1)
T["PL_GPU_OFFER"] = f(L5_OP["rate"], 0)
T["PL_GPU_SENT"] = f(L5_OP["offered"]["median"], 2)
T["PL_GPU_TTFT99"] = f(L5_OP["ttft_p99"]["median"], 0)
T["PL_GPU_NEXT"] = f(L5_NEXT["rate"], 0)
T["PL_GPU_NEXT_GOOD"] = pct(L5_NEXT["good_share"]["median"])
T["PL_GPU_CEIL"] = f(L5["capacity_mid40"]["median"], 1)
T["PL_GPU1_TTFT"] = f(inf("vllm.one.ttft_ms.median"), 1)
T["PL_COST_REPLY16"] = f"{PRICE['rtx5090'] / (INPUT['gpu_rps'] * 3600):.6f}"
T["PL_COST_REPLYNEXT"] = f"{PRICE['rtx5090'] / (L5_NEXT['served_req_s']['median'] * 3600):.6f}"
T["PL_GPU_NEXT_RPS"] = f(L5_NEXT["served_req_s"]["median"], 1)
T["PL_TARGET"] = f(INPUT["target"], 1)
T["PL_TARGET_PCT"] = pct(INPUT["target"])
T["PL_GROWTH_PCT"] = pct(INPUT["growth"])
T["PL_LEAD"] = f(INPUT["lead"], 0)
if cpu:
    p = plan(INPUT)
    T["CPU_READ"] = f(CPU_READ, 3)
    T["CPU_IDLE"] = f(med(cpu["summary"]["idle_core_ms_per_s"]), 0)
    T["CPU_MSG"] = f(CPU_MSG, 2)
    T["PL_PEAK_MSG"] = f(p["peak"], 0)
    T["PL_PEAK_READS"] = f(p["reads"], 0)
    T["PL_CORES"] = f(p["cores"], 2)
    T["PL_CORES_T"] = f(p["cores"] / INPUT["target"], 2)
    T["PL_N"] = f(p["n"], 0)
    T["PL_N15"] = f(p["n15"], 1)
    T["PL_NZ"] = f(p["nz"], 0)
    T["PL_PER_ZONE"] = ", ".join(str(p["nz"] // INPUT["zones"] + (1 if k < p["nz"] % INPUT["zones"] else 0)) for k in range(INPUT["zones"])).rsplit(", ", 1)[0] + " and " + str(p["nz"] // INPUT["zones"])
    T["PL_NZ_LEFT"] = f(p["nz"] - -(-p["nz"] // INPUT["zones"]), 0)
    T["PL_CONNS"] = f(p["conns"], 0)
    T["PL_CONN_COPIES"] = f(p["conn_copies"], 0)
    T["PL_GPU_RAW"] = f(p["gpu_raw"], 1)
    T["PL_GPU_N"] = f(p["g"], 0)
    T["PL_GPU_NZ"] = f(p["gz"], 0)
    T["PL_GPU_NZ_G"] = f(p["gz_g"], 0)
    T["PL_GROWTH_X"] = f(p["grow"], 2)
    T["PL_COST_HR"] = f(p["cost_hr"], 2)
    T["PL_GPU_SHARE"] = pct(p["cost_gpu"] / p["cost_hr"], 1)
    T["PL_COST_MSG"] = f"{p['cost_msg']:.6f}"
    T["PL_COST_GPU_MSG"] = f"{p['cost_gpu_msg']:.6f}"
    T["PL_COST_APP_MSG"] = f"{p['cost_app_msg']:.7f}"
    T["ST_USABLE_RAND"] = f(w("knee.capacity_rps") * 0.8, 0)
    T["PL_COST_X"] = f(p["cost_gpu_msg"] / (PRICE["rtx5090"] / 3600 / INPUT["gpu_rps"]), 1)
    T["PL_MS_PER_MSG"] = f(p["ms_per_msg"], 2)
    T["PL_MSG_PER_CORE"] = f(1000 / p["ms_per_msg"], 0)
    T["PL_COPY_MSGS"] = f(1000 / p["ms_per_msg"] * INPUT["target"], 0)
    T["PL_RATIO_WORK"] = f((1000 / p["ms_per_msg"]) / INPUT["gpu_rps"], 0)
    T["PL_RATIO_PRICE"] = f(PRICE["rtx5090"] / (M7I / 4), 0)
    L6["plan"] = {"input": INPUT, "out": p}

# ------------------------------------------------------------------ section 4: load balancing
lb = run("lb")
if lb:
    S = lb["summary"]
    PN = {"random": "RAND", "round_robin": "RR", "two_choices": "P2C", "least_outstanding": "LO"}
    L6["lb"] = {}
    rows = ""
    for kind in ("same", "mixed", "slow"):
        L6["lb"][kind] = {}
        for pol in ("random", "round_robin", "two_choices", "least_outstanding"):
            g_ = lambda k: med(S[f"{kind}_{pol}_{k}"])
            d = {"p50": g_("p50_ms"), "p99": g_("p99_ms"), "mean": g_("mean_ms"), "share0": g_("share_copy1"),
                 "idle": g_("idle_beside_queue"), "maxq": g_("max_in_flight")}
            L6["lb"][kind][pol] = d
            K = f"LB_{kind.upper()}_{PN[pol]}"
            T[K + "_P50"], T[K + "_P99"], T[K + "_MEAN"] = ms(d["p50"]), ms(d["p99"]), ms(d["mean"])
            T[K + "_SHARE0"], T[K + "_IDLE"], T[K + "_MAXQ"] = pct(d["share0"], 1), pct(d["idle"]), f(d["maxq"], 0)
        T[f"LB_{kind.upper()}_RATE"] = f(med(S[f"{kind}_rate"]), 0)
    T["LB_CAP"] = f(med(S["cap_rps"]), 0)
    T["LB_SAME_RR_WORSE"] = pct(L6["lb"]["same"]["round_robin"]["p99"] / L6["lb"]["same"]["least_outstanding"]["p99"] - 1)
    slow_rate = med(S["slow_rate"])
    T["LB_SLOW_QUARTER"] = f(slow_rate / 4, 0)
    T["LB_SLOW_RHO"] = pct(slow_rate / 4 * 12.4 / 1000)
    T["LB_LAG99"] = ms(max(med(v) for k, v in S.items() if k.endswith("_lag_p99_ms") and k not in ("slow_random_lag_p99_ms", "slow_round_robin_lag_p99_ms")))
    T["LB_LAG99_BLIND"] = ms(max(med(S[k]) for k in ("slow_random_lag_p99_ms", "slow_round_robin_lag_p99_ms")))
    T["LB_SLOW_CAP1"] = f(1000 / 12.4, 0)
    T["LB_SLOW_TIMES"] = f(slow_rate / 4 / (1000 / 12.4), 1)
    for pol, P_ in (("random", "RAND"), ("round_robin", "RR"), ("two_choices", "P2C"), ("least_outstanding", "LO")):
        ps = [next(p for p in r["points"] if p["kind"] == "slow" and p["policy"] == pol) for r in lb["repeats"]]
        un = statistics.median([(p["sent"] - p["ok"]) / p["sent"] for p in ps])
        un1 = statistics.median([(p["sent"] - p["ok"]) / max(1, round(p["share_per_copy"][0] * p["sent"])) for p in ps])
        T[f"LB_SLOW_{P_}_UNANS"] = pct(un, 1) if un else "none"
        T[f"LB_SLOW_{P_}_UNANS1"] = pct(un1)
        L6["lb"]["slow"][pol]["unanswered"] = un
    ls = run("lbslow")   # the slow-copy row comes from this run: every policy on a fresh stack (in run lb each policy
    if ls:               # followed the one before on the same stack, and the blind policies left thousands of reads behind)
        PN_ = {"random": "RAND", "round_robin": "RR", "two_choices": "P2C", "least_outstanding": "LO"}
        for pol, P_ in PN_.items():
            ps = [p for p in ls["points"] if p["policy"] == pol]
            mm = lambda fn: statistics.median([fn(p) for p in ps])
            d = {"p50": mm(lambda p: p["latency_ms"]["p50"]), "p99": mm(lambda p: p["latency_ms"]["p99"]), "mean": mm(lambda p: p["latency_ms"]["mean"]),
                 "share0": mm(lambda p: p["share_per_copy"][0]), "idle": mm(lambda p: p["idle_beside_queue"]), "maxq": mm(lambda p: p["max_in_flight_one_copy"]),
                 "unanswered": mm(lambda p: (p["sent"] - p["ok"]) / p["sent"]),
                 "unans1": mm(lambda p: p["status_per_copy"][0].get("TimeoutError", 0) / sum(p["status_per_copy"][0].values())),
                 "to1": mm(lambda p: p["status_per_copy"][0].get("TimeoutError", 0)), "n1": mm(lambda p: sum(p["status_per_copy"][0].values())),
                 "busy1": mm(lambda p: p["copy1_busy_share"]), "others99": mm(lambda p: max(p["p99_per_copy_ms"][1:])),
                 "lag99": mm(lambda p: p["send_lag_ms"]["p99"]),
                 "first10": mm(lambda p: p["answered_per_10s_copy1"][0] / 10),
                 "later": mm(lambda p: statistics.median(p["answered_per_10s_copy1"][2:12]) / 10)}
            L6["lb"]["slow"][pol] = d
            K = f"LB_SLOW_{P_}"
            T[K + "_P50"], T[K + "_P99"], T[K + "_MEAN"] = ms(d["p50"]), ms(d["p99"]), ms(d["mean"])
            T[K + "_SHARE0"], T[K + "_IDLE"], T[K + "_MAXQ"] = pct(d["share0"], 1), pct(d["idle"]), f(d["maxq"], 0)
            T[K + "_UNANS"] = pct(d["unanswered"], 1) if d["unanswered"] else "none"
            T[K + "_UNANS1"] = pct(d["unans1"])
            T[K + "_TO1"], T[K + "_N1"] = f(d["to1"], 0), f(d["n1"], 0)
            T[K + "_BUSY1"] = pct(d["busy1"])
        B = [L6["lb"]["slow"][p_] for p_ in ("random", "round_robin")]
        T["LBS_C1_P99_S"] = f(statistics.median(max(p["p99_per_copy_ms"][0], 0) for p in ls["points"] if p["policy"] == "round_robin") / 1000, 1)
        T["LB_SLOW_P99_BLIND_S"] = f(min(b_["p99"] for b_ in B) / 1000, 0)
        T["LB_SLOW_OTHERS"] = f(max(b_["others99"] for b_ in B), 0)
        T["LB_SLOW_RR_OTHERS"], T["LB_SLOW_RAND_OTHERS"] = f(L6["lb"]["slow"]["round_robin"]["others99"], 0), f(L6["lb"]["slow"]["random"]["others99"], 0)
        oth = lambda pols: [max(p["p99_per_copy_ms"][1:]) for p in ls["points"] if p["policy"] in pols]   # the other copies' worst p99, per repeat
        T["LBS_OTH_MIN"], T["LBS_OTH_MAX"] = f(min(oth(("random", "round_robin"))), 0), f(max(oth(("random", "round_robin"))), 0)
        T["LBS_OTH_LOOK"] = f(math.ceil(max(oth(("two_choices", "least_outstanding")))), 0)
        T["LB_LAG99_BLIND"] = ms(max(b_["lag99"] for b_ in B))
        T["LBS_FIRST"] = f(statistics.median([b_["first10"] for b_ in B]), 0)
        T["LBS_RATE_LATER"] = f(statistics.median([b_["later"] for b_ in B]), 0)
        T["LBS_BUSY"] = pct(min(b_["busy1"] for b_ in B), 1)
        T["LBS_OTHER_ERR"] = f(sum(v for p in ls["points"] for c in p["status_per_copy"] for k, v in c.items() if k not in ("200", "TimeoutError")), 0)
        T["LB_SLOW_FATE"] = ("In run lbslow copy 1 answered about "
                             f"{T['LBS_FIRST']} reads a second in the first 10 s, close to the {T['LB_SLOW_CAP1']} it can serve, but about {T['LBS_RATE_LATER']} a second "
                             f"once thousands were waiting, while its core stayed busy ({T['LBS_BUSY']} of the run, from its container's CPU counter); where that core time went inside the app was not measured. "
                             f"Its reads waited for minutes: under round robin, {T['LB_SLOW_RR_TO1']} of the {T['LB_SLOW_RR_N1']} sent to it were still unanswered when the client gave up at 120 s "
                             f"(random: {T['LB_SLOW_RAND_TO1']} of {T['LB_SLOW_RAND_N1']}), and the p99 of its answered reads is {T['LBS_C1_P99_S']} s (all four copies' together: {T['LB_SLOW_P99_BLIND_S']} s). "
                             "")
    T["LB_SLOW_FLEET"] = f(3 * w("knee.capacity_rps") + 1000 / 12.4, 0)
    T["LB_SLOW_FLEETPCT"] = pct(int(T["LB_SLOW_RATE"].replace(",", "")) / (3 * w("knee.capacity_rps") + 1000 / 12.4))
    T["LB_SLOW_FAIR"] = pct((1000 / 12.4) / (3 * 1000 / 4.4 + 1000 / 12.4))
    snaps = next(p for p in lb["repeats"][0]["points"] if p["kind"] == "same" and p["policy"] == "random").get("snaps_first_10s")
    if snaps:
        L6["lb_snaps"] = {pol: next(p for p in lb["repeats"][0]["points"] if p["kind"] == "same" and p["policy"] == pol)["snaps_first_10s"][:250]
                          for pol in ("random", "round_robin", "two_choices", "least_outstanding")}
    T["LB_ROWS"] = "".join(
        f'<tr><td>{lab}</td>' + "".join(('<td class="n">minutes*</td>' if L6["lb"][kind][pol]["p99"] > 10000 else f'<td class="n">{ms(L6["lb"][kind][pol]["p99"])} ms</td>') for pol in ("random", "round_robin", "two_choices", "least_outstanding")) + '</tr>'
        for kind, lab in (("same", "every read 4 ms, 90% busy"), ("mixed", "1 in 10 reads 22 ms, the rest 2 ms, 90% busy"), ("slow", "copy 1 three times slower, 70% busy")))

# ------------------------------------------------------------------ Advanced: formulas and the earlier version's experiments
def supermarket(lam, d):
    """Mitzenmacher's many-server limit: mean time in the system, in service times, for d choices (d=1: M/M/1)."""
    if d == 1:
        return 1 / (1 - lam)
    return sum(lam ** ((d ** i - d) / (d - 1)) for i in range(1, 200))


T["ADV_SM_ROWS"] = "".join(f'<tr><td>{pct(l)}</td>' + "".join(f'<td class="n">{f(supermarket(l, d), 2)}</td>' for d in (1, 2, 3)) + '</tr>'
                           for l in (0.5, 0.7, 0.9, 0.95, 0.99))


def erlang_c(c, a):
    top = a ** c / math.factorial(c) * c / (c - a)
    return top / (sum(a ** k / math.factorial(k) for k in range(c)) + top)


A_POOL = 3472 * 0.001
T["ADV_POOL_ROWS"] = "".join(f'<tr><td class="n">{c}</td><td class="n">{pct(A_POOL / c)}</td><td class="n">{pct(erlang_c(c, A_POOL), 1)}</td></tr>'
                             for c in (4, 5, 6, 8, 10))
OLD = json.load(open(os.path.join(SRC, "inputs/old_page_data.json")))
T["ADV_E1_ROWS"] = "".join(f'<tr><td class="n">{h["rate"]}</td><td class="n">{f(h["achieved_rate"], 1)}</td><td class="n">{pct(h["util"])}</td>'
                           f'<td class="n">{f(h["p50"], 1)}</td><td class="n">{f(h["p99"], 1)}</td></tr>' for h in OLD["hockey"])
c2 = OLD["co"]
T["ADV_E2_CL"] = f(c2["closed"]["send"]["p99"], 1)
T["ADV_E2_CLC"] = f(c2["closed"]["sched"]["p99"], 0)
T["ADV_E2_OP"] = f(c2["open"]["sched"]["p99"], 0)
polname = {"random": "random", "rr": "round robin", "p2c": "two choices", "lor": "least outstanding"}
rows = ""
for grp, lab in (("lb70_", "75% busy"), ("lb90_", "96% busy"), ("lb70slow_", "75%, one server 3 times slower")):
    for pol in ("random", "rr", "p2c", "lor"):
        e = next(x for x in OLD["lb"] if x["tag"] == grp + pol)
        rows += (f'<tr><td>{lab}</td><td>{polname[pol]}</td><td class="n">{f(e["p50"], 1)}</td><td class="n">{f(e["p99"], 0)}</td>'
                 f'<td class="n">{pct(e["share_slowest"], 1)}</td></tr>')
T["ADV_E3_ROWS"] = rows
gl = OLD["gil"]
T["ADV_GIL_ROWS"] = "".join(
    f'<tr><td>{lab}</td><td class="n">{f(gl["gil"]["cpu"][k], 3)} s</td><td class="n">{f(gl["ft"]["cpu"][k], 3)} s</td></tr>'
    for k, lab in (("one_job", "one job"), ("sequential", "four jobs, one after another"), ("threads", "four jobs on four threads"),
                   ("processes", "four jobs on four processes")))
T["ADV_GIL_IO"] = (f'{f(gl["gil"]["io_100_jobs"]["threads_100"], 3)} s on 100 threads and {f(gl["gil"]["io_100_jobs"]["asyncio_100"], 3)} s '
                   f'with asyncio, against {gl["gil"]["io_100_jobs"]["sequential_estimate"]} s one after another')

os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
json.dump({"tokens": T}, open(os.path.join(SRC, "out/l6.json"), "w"), indent=1)
open(os.path.join(SRC, "parts/22_js_l6_data.js"), "w").write(
    "/* Written by src/lab6/l6_data.py from this page's runs, the course world, the inference course and dated prices. */\n"
    "window.L6=" + json.dumps(L6, separators=(",", ":")) + ";\n")
print(len(T), "tokens")
