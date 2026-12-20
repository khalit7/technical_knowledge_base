"""Lesson 5's calculated numbers (queueing theory; calculated, not measured) and the page's data part.

Reads the world's canonical numbers (../../src/world/numbers.json) and this page's runs (src/runs/l5_*.json); writes
src/out/l5.json (every number the page quotes, by key) and src/parts/22_js_lq_data.js (window.LQ, the figures' data).
Formulas (every one in the page's "Why ...?" asides):
  M/M/1   time in system T is exponential with mean S / (1 - rho): mean S/(1-rho), p-quantile -ln(1-p) S/(1-rho)
  M/D/1   mean wait (Pollaczek-Khinchine) rho S / (2 (1 - rho)); percentiles by simulation (Lindley's recursion)
  Kingman mean wait ~ rho/(1-rho) * (ca^2 + cs^2)/2 * S
  M/M/c   Erlang C: P(wait) = C(c, a); mean wait C S / (c (1 - rho)); P(T > t) exact (a mixture, below)
  M/D/c   by simulation (FCFS, c servers, Kiefer-Wolfowitz: each arrival takes the earliest free server)
  fan-out 1 - (1 - p)^n
Run: python3 src/code/l5_theory.py (build.sh runs it)."""
import heapq
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.normpath(os.path.join(SRC, "..", "..", "src", "world"))
NUM = json.load(open(os.path.join(WORLD, "numbers.json")))


def nv(k):
    return NUM[k]["value"]


def run(name):
    p = os.path.join(SRC, "runs", f"l5_{name}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def mm1_q(S, rho, p):
    return -math.log(1 - p) * S / (1 - rho)


def erlang_c(c, a):
    """Probability an arrival waits in M/M/c with offered load a = lambda * S (Erlang C)."""
    s = sum(a ** k / math.factorial(k) for k in range(c))
    top = a ** c / math.factorial(c) * c / (c - a)
    return top / (s + top)


def mmc(c, rho, S=1.0, p=0.99):
    """M/M/c: P(wait), mean wait, mean time in system, p-quantile of the time in system (exact, by bisection)."""
    a = c * rho
    C = erlang_c(c, a)
    mu = 1 / S
    r = c * mu - c * rho * mu          # rate of the wait's exponential part
    def tail(t):                       # P(T > t): no wait -> T = service; wait -> T = Exp(r) + Exp(mu)
        if abs(r - mu) < 1e-12:
            two = (1 + mu * t) * math.exp(-mu * t)
        else:
            two = (r * math.exp(-mu * t) - mu * math.exp(-r * t)) / (r - mu)
        return (1 - C) * math.exp(-mu * t) + C * two
    lo, hi = 0.0, 1.0
    while tail(hi) > 1 - p:
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if tail(mid) > 1 - p else (lo, mid)
    Wq = C * S / (c * (1 - rho))
    return {"p_wait": C, "mean_wait": Wq, "mean": Wq + S, "q": hi}


def sim_c(c, rho, S, service="D", n=400_000, seed=1, ps=(50, 99)):
    """FCFS queue with c servers, Poisson arrivals at rho * c / S, service exactly S ("D") or exponential ("M")."""
    rng = random.Random(seed)
    free = [0.0] * c
    t, out = 0.0, []
    lam = rho * c / S
    for k in range(n):
        t += rng.expovariate(lam)
        f = heapq.heappop(free)
        start = max(t, f)
        s = S if service == "D" else rng.expovariate(1 / S)
        heapq.heappush(free, start + s)
        if k >= n // 10:
            out.append(start + s - t)
    out.sort()
    q = lambda p: out[min(len(out) - 1, int(p / 100 * len(out)))]
    return {"mean": sum(out) / len(out), **{f"p{p}": q(p) for p in ps}}


CACHE_F = os.path.join(SRC, "out", "l5_cache.json")
CACHE = json.load(open(CACHE_F)) if os.path.exists(CACHE_F) else {}


def cached(key, fn):
    """Slow calculations (exact M/D/1 quantiles, long M/D/c simulations) are kept by their inputs in src/out/l5_cache.json."""
    if key not in CACHE:
        CACHE[key] = fn()
        os.makedirs(os.path.dirname(CACHE_F), exist_ok=True)
        json.dump(CACHE, open(CACHE_F, "w"), indent=0, sort_keys=True)
    return CACHE[key]


def md1_p99(rho, S):
    from md_exact import q_system
    return cached(f"md1_p99|{rho:.6f}|{S:.6f}", lambda: q_system(rho, S, 0.99))


def mdc_p99_seeds(c, rho, S, seeds=tuple(range(31, 95)), n=4_000_000):
    return cached(f"mdc_p99|{c}|{rho:.6f}|{S:.6f}|{n}|{','.join(map(str, seeds))}",
                  lambda: [sim_c(c, rho, S, "D", n=n, seed=sd)["p99"] for sd in seeds])


def r3(x, d=3):
    return None if x is None else round(x, d)


def main():
    out = {}
    S = nv("knee.S_ms")
    off = nv("knee.theory_offset_ms")
    cap = nv("knee.capacity_rps")
    out["S_ms"], out["offset_ms"], out["capacity_rps"] = S, off, cap
    out["service_server_p50_ms"] = nv("knee.service_server_p50_ms")
    # utilisation worked instance: 80% of capacity
    lam80 = 0.8 * cap
    out["rate_80"] = r3(lam80, 1)
    out["rho_check_80"] = r3(lam80 * S / 1000, 3)
    out["gap_80_ms"] = r3(1000 / lam80, 2)
    out["gap_90_ms"] = r3(1000 / (0.9 * cap), 2)
    out["rate_by_util"] = {str(u): r3(u * cap, 1) for u in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.0)}
    # a dashboard's service time (the server's own timer) against the real one
    sd = out["service_server_p50_ms"]
    out["dash_S_ms"] = sd
    out["dash_rate_95"] = r3(0.95 * 1000 / sd, 1)
    out["dash_real_util_95"] = r3(0.95 * S / sd, 3)
    # M/M/1 multiples of S: mean time in system; mean wait
    out["mm1_mean_mult"] = {str(u): r3(1 / (1 - u), 2) for u in (0.5, 0.7, 0.8, 0.9, 0.95)}
    out["mm1_wait_mult"] = {str(u): r3(u / (1 - u), 2) for u in (0.5, 0.7, 0.8, 0.9, 0.95)}
    out["md1_wait_mult"] = {str(u): r3(u / (2 * (1 - u)), 2) for u in (0.5, 0.7, 0.8, 0.9, 0.95)}
    out["ln100"] = r3(math.log(100), 3)
    # the knee's ratios (from canonical medians)
    k = lambda a, u, q: nv(f"knee.{a}_{u}_{q}_ms")
    out["p99_ratio_80_50"] = r3(k("poisson", 0.8, "p99") / k("poisson", 0.5, "p99"), 2)
    out["p99_ratio_90_80"] = r3(k("poisson", 0.9, "p99") / k("poisson", 0.8, "p99"), 2)
    # Kingman at 80% (multiples of S)
    out["kingman_80"] = {str(cs): r3(0.8 / 0.2 * (1 + cs ** 2) / 2, 2) for cs in (0, 1, 2)}
    out["kingman_90_even_constant"] = r3(0.9 / 0.1 * (0 + 0) / 2, 2)
    # Little's law on the knee (mean time from canonical medians; product of medians, approximate)
    out["little_knee"] = {str(u): {"rate": r3(u * cap, 1), "mean_ms": k("poisson", u, "mean"),
                                   "L": r3(u * cap * k("poisson", u, "mean") / 1000, 2)} for u in (0.5, 0.8, 0.9)}
    out["little_closed"] = {"rps": nv("request.closed64_rps"), "avg_ms": nv("request.closed64_avg_ms"),
                            "L": nv("request.littles_law_users")}
    out["send_total_ms"] = nv("request.send_total_p50_ms")
    out["first_token_ms"] = nv("request.send_first_token_p50_ms")
    out["little_1000_streams"] = r3(1000 * nv("request.send_total_p50_ms") / 1000, 0)
    # fan-out
    out["fanout"] = {str(n): r3(1 - 0.99 ** n, 4) for n in (1, 5, 10, 20, 50, 100)}
    out["fanout_dean_2000"] = r3(1 - 0.9999 ** 2000, 4)
    out["p9999_for_100"] = r3(1 - 0.99 ** (1 / 100), 6)
    # M/M/c against c M/M/1, multiples of S, at 90% (the old page's table, recomputed)
    m8 = mmc(8, 0.9)
    m1 = mmc(1, 0.9)
    out["mmc_8_90"] = {"mean": r3(m8["mean"], 2), "p99": r3(m8["q"], 2), "p_wait": r3(m8["p_wait"], 3)}
    out["mm1_90"] = {"mean": r3(m1["mean"], 2), "p99": r3(m1["q"], 2), "mean_wait": r3(m1["mean_wait"], 2)}
    out["mmc_ratio_90"] = r3(m1["q"] / m8["q"], 1)
    out["mm1_70_mean_wait"] = r3(mmc(1, 0.7)["mean_wait"], 2)
    out["mm8_90_mean_wait"] = r3(m8["mean_wait"], 2)
    out["erlang_table"] = {str(c): {str(u): {"p_wait": r3(mmc(c, u)["p_wait"], 3), "mean": r3(mmc(c, u)["mean"], 2),
                                             "p99": r3(mmc(c, u)["q"], 2)} for u in (0.5, 0.7, 0.8, 0.9, 0.95)}
                           for c in (1, 2, 4, 8, 16)}
    # the app's own time per request in the knee run's sequential check (500 reads one at a time), median of repeats
    kr = json.load(open(os.path.join(WORLD, "runs", "knee.json")))
    med = lambda xs: sorted(xs)[len(xs) // 2]
    out["seq_app_p50_ms"] = med([r["service"]["app"]["p50"] for r in kr["repeats"]])
    out["seq_app_p99_ms"] = med([r["service"]["app"]["p99"] for r in kr["repeats"]])
    # illustrative timelines (calculated, seeded): one server, every request exactly S, arrivals at a share of capacity
    def timeline(util, kind, n, seed):
        rng = random.Random(seed)
        t, free, rows = 0.0, 0.0, []
        for i in range(n):
            t += rng.expovariate(util / S) if kind == "poisson" else S / util
            start = max(t, free)
            free = start + S
            rows.append([r3(t, 2), r3(start - t, 2), r3(S, 2)])
        return rows
    tl = {"p80": timeline(0.8, "poisson", 12, 5), "p90": timeline(0.9, "poisson", 12, 3), "e90": timeline(0.9, "even", 12, 3)}
    out["timelines"] = tl
    # page data
    fig = {"knee": {}, "S": S, "offset": off, "cap": cap, "tl": tl}
    for a in ("poisson", "even"):
        for q in ("p50", "p99", "mean"):
            fig["knee"][f"{a}_{q}"] = [[u, k(a, u, q)] for u in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95)]
            fig["knee"][f"{a}_{q}_spread"] = [[u, NUM[f"knee.{a}_{u}_{q}_ms"]["spread"]] for u in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.0)]
            fig["knee"][f"{a}_{q}_100"] = k(a, 1.0, q)
    for m in ("mm1", "md1"):
        for q in ("p50", "p99", "mean"):
            fig["knee"][f"{m}_{q}"] = [[u, nv(f"knee.theory_{m}_{u}_{q}_ms")] for u in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95)]
    # the M/D/1 p99 line from the exact distribution (the world's line is a simulation, 2 to 4% high at 90 and 95%)
    fig["knee"]["md1_p99"] = [[u, r3(md1_p99(u, S) + off, 2)] for u in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95)]
    out["md1_p99_exact"] = {str(u): v for u, v in fig["knee"]["md1_p99"]}
    out["md1_p99_world_sim"] = {str(u): nv(f"knee.theory_md1_{u}_p99_ms") for u in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95)}
    # what sits inside and outside S: the app's own timer (app + database spans), one read at a time, mean and p50
    kr0 = json.load(open(os.path.join(WORLD, "runs", "knee.json")))
    md = lambda xs: sorted(xs)[len(xs) // 2]
    out["timer_mean_ms"] = r3(md([r["service"]["app"]["mean"] + r["service"]["db"]["mean"] for r in kr0["repeats"]]), 3)
    out["timer_mean_range"] = [r3(min(r["service"]["app"]["mean"] + r["service"]["db"]["mean"] for r in kr0["repeats"]), 2),
                               r3(max(r["service"]["app"]["mean"] + r["service"]["db"]["mean"] for r in kr0["repeats"]), 2)]
    out["timer_plan_rate_95"] = r3(0.95 * 1000 / out["timer_mean_ms"], 1)
    out["timer_plan_real_util"] = r3(0.95 * S / out["timer_mean_ms"], 3)
    lag = lambda a, u: md([pt["send_lag_ms"]["mean"] for r in kr0["repeats"] for pt in r["points"] if pt["arrivals"] == a and pt["util_target"] == u])
    out["send_lag_mean_ms"] = {f"{a}_{u}": r3(lag(a, u), 3) for a in ("poisson", "even") for u in (0.3, 0.5, 0.7, 0.8, 0.9, 0.95)}
    p50ml = lambda a, u: md([pt["latency_ms"]["p50"] - pt["send_lag_ms"]["mean"] for r in kr0["repeats"] for pt in r["points"] if pt["arrivals"] == a and pt["util_target"] == u])
    out["even_p50_minus_lag"] = {str(u): r3(p50ml("even", u), 2) for u in (0.3, 0.5, 0.7)}
    h = run("hist")
    if h:
        fig["hist"] = h["drawn"]
        out["hist"] = h["drawn"]["summary"]
        out["hist_capacity"] = [r["capacity_rps"] for r in h["repeats"]]
        out["hist_share_above_mean"] = h["drawn"]["share_above_mean"]
        out["hist_p99_repeats"] = [r["latency_ms"]["p99"] for r in h["repeats"]]
    s = run("streams")
    if s:
        out["streams"] = {kk: v["median"] for kk, v in s["summary"].items()}
        out["streams_spread"] = {kk: v["spread"] for kk, v in s["summary"].items()}
    fig["erl"] = out["erlang_table"]
    if s:   # the streams figure: the repeat whose client-side mean is the median, its gauge series, and its lambda x W
        def pick(rate):
            pts = sorted([r for r in s["repeats"] if r["rate_set"] == rate], key=lambda r: r["stub_gauge_mean"])
            return pts[len(pts) // 2]
        a, b = pick(10), pick(20)
        fig["streams"] = {"window": a["window_s"], "series10": a["gauge_series"], "series20": b["gauge_series"],
                          "l10": a["little_rate_x_duration"], "l20": b["little_rate_x_duration"],
                          "g10": a["stub_gauge_mean"], "g20": b["stub_gauge_mean"], "rep10": a["repeat"], "rep20": b["repeat"]}
        out["streams_drawn"] = {k: v for k, v in fig["streams"].items() if not k.startswith("series")}
    p = run("pool")
    if p:
        utils = [0.5, 0.7, 0.8, 0.9, 0.95]
        sm = {kk: v["median"] for kk, v in p["summary"].items()}
        out["pool"] = sm
        out["pool_spread"] = {kk: v["spread"] for kk, v in p["summary"].items()}
        cap_split, cap_shared = sm["cap_split_rps"], sm["cap_shared_rps"]
        cap = sm["cap_used_rps"]
        S_split = 4000 / cap_split          # ms per read on one copy (saturated)
        S_shared = 4000 / cap_shared        # ms per read per sender cycle, round trip included
        out["pool_S_split_ms"], out["pool_S_shared_ms"] = r3(S_split), r3(S_shared)
        out["pool_copy_caps"] = [r["copy_caps_rps"] for r in p["repeats"]]
        rows, th = [], {"split": [], "shared": []}
        for u in utils:
            rate = u * cap
            rho_split, rho_shared = rate * S_split / 4000, rate * S_shared / 4000
            a = md1_p99(rho_split, S_split)                   # exact
            b = mdc_p99_seeds(4, rho_shared, S_shared)        # four seeds of four million arrivals each
            th["split"].append({"u": u, "rate": r3(rate, 1), "rho": r3(rho_split, 3), "p99": r3(a + off, 1)})
            th["shared"].append({"u": u, "rate": r3(rate, 1), "rho": r3(rho_shared, 3), "p99": r3(sum(b) / len(b), 1),
                                 "p99_seeds": [r3(v, 1) for v in b]})
        out["pool_theory"] = th
        x = lambda u: r3(u * cap / cap_split, 4)     # load as a share of the split capacity (the x axis)
        fig["pool"] = {"split_p99_x": [[x(u), sm[f"split_{u}_p99_ms"]] for u in utils],
                       "shared_p99_x": [[x(u), sm[f"shared_{u}_p99_ms"]] for u in utils],
                       "th_split_x": [[x(t["u"]), t["p99"]] for t in th["split"]],
                       "th_shared_x": [[x(t["u"]), t["p99"]] for t in th["shared"]],
                       "ymax": 20 * math.ceil(max(sm[f"split_{u}_p99_ms"] for u in utils) * 1.1 / 20)}
        h = ('<table class="dl-t"><tr><th>Reads per second</th><th>Busy, split / shared</th><th>Split: p50, p99 (spread)</th>'
             '<th>4 &times; M/D/1 p99</th><th>Shared: p50, p99 (spread)</th><th>M/D/4 p99</th></tr>')
        for i, u in enumerate(utils):
            ts, tc = th["split"][i], th["shared"][i]
            h += (f'<tr><td class="n">{ts["rate"]:.0f}</td><td class="n">{ts["rho"]*100:.0f}% / {tc["rho"]*100:.0f}%</td>'
                  f'<td class="n">{sm[f"split_{u}_p50_ms"]:.1f}, {sm[f"split_{u}_p99_ms"]:.1f} ms ({out["pool_spread"][f"split_{u}_p99_ms"]:.2f})</td>'
                  f'<td class="n">{ts["p99"]:.1f} ms</td>'
                  f'<td class="n">{sm[f"shared_{u}_p50_ms"]:.1f}, {sm[f"shared_{u}_p99_ms"]:.1f} ms ({out["pool_spread"][f"shared_{u}_p99_ms"]:.2f})</td>'
                  f'<td class="n">{tc["p99"]:.1f} ms</td></tr>')
        fig["pooltab"] = h + '</table>'

    # tokens the page's parts carry as @KEY@ (build.sh fills them from here, so every quoted run number traces to a run file)
    tok = {}
    f1 = lambda v: f"{v:.1f}"
    if s:
        sm = out["streams"]
        # the table quotes one repeat per rate (the one drawn: the median by the stub's count), so its columns multiply out
        dr = {10: pick(10), 20: pick(20)}
        for rate in (10, 20):
            r = dr[rate]
            tok[f"R{rate}"] = f"{r['rate_measured']:.3f}"
            tok[f"D{rate}"] = f"{r['duration_ms']['mean'] / 1000:.3f}"
            tok[f"L{rate}"] = f1(r["little_rate_x_duration"])
            tok[f"G{rate}"] = f1(r["stub_gauge_mean"])
        tok["L10r"] = f"{dr[10]['little_rate_x_duration']:.0f}"
        tok["STREAMSPREAD"] = (f"{min(x['stub_gauge_mean'] for x in s['repeats'] if x['rate_set']==10):.1f} to {max(x['stub_gauge_mean'] for x in s['repeats'] if x['rate_set']==10):.1f}")
        tok["STREAMDETAIL"] = (f"the core stack on default settings (no burn_ms), the model stub at 35.1 ms then 9.73 ms a token for 256 tokens; "
                               f"messages at random at 10 and 20 a second for 40 s after 6 s of warm-up, three repeats each. "
                               f"The generator's own count of messages in flight (from its timestamps; median of three) was {f1(sm['10_client_in_flight_mean'])} and {f1(sm['20_client_in_flight_mean'])}, "
                               f"slightly above the stub's count because it includes the app's own few milliseconds per message; "
                               f"the stub's gauge was read every 0.2 s ({s['repeats'][0]['stub_gauge_samples']} readings a window). "
                               f"The table quotes the repeat drawn in the figure for each rate (the middle one by the stub's count; the counts at 10 a second ranged over the repeats from {tok['STREAMSPREAD']}, because the random arrivals gave " + f"{min(x['rate_measured'] for x in s['repeats'] if x['rate_set']==10):.1f} to {max(x['rate_measured'] for x in s['repeats'] if x['rate_set']==10):.1f} messages a second). "
                               f"The median reply took {sm['10_duration_p50_ms']:,.0f} ms at both rates: at 20 messages a second the app relayed about {20*256:,} tokens a second on its one core without slowing the replies.")
    if p:
        th = out["pool_theory"]
        psm = out["pool"]
        for i, u in enumerate([0.5, 0.7, 0.8, 0.9, 0.95]):
            k = str(int(u * 100))
            tok[f"PR{k}"] = f"{th['split'][i]['rate']:.0f}"
            tok[f"PBS{k}"] = f"{th['split'][i]['rho'] * 100:.0f}"
            tok[f"PBH{k}"] = f"{th['shared'][i]['rho'] * 100:.0f}"
            tok[f"PSP{k}"] = f1(psm[f"split_{u}_p99_ms"])
            tok[f"PSH{k}"] = f1(psm[f"shared_{u}_p99_ms"])
            tok[f"PSP50{k}"] = f1(psm[f"split_{u}_p50_ms"])
            tok[f"PSH50{k}"] = f1(psm[f"shared_{u}_p50_ms"])
            tok[f"TSP{k}"] = f1(th["split"][i]["p99"])
            tok[f"TSH{k}"] = f1(th["shared"][i]["p99"])
            tok[f"PSPS{k}"] = f"{out['pool_spread'][f'split_{u}_p99_ms']:.2f}"
            tok[f"PSHS{k}"] = f"{out['pool_spread'][f'shared_{u}_p99_ms']:.2f}"
        tok["CAPSPLIT"] = f"{psm['cap_split_rps']:.0f}"
        tok["CAPSHARED"] = f"{psm['cap_shared_rps']:.0f}"
        tok["SSPLIT"] = f"{out['pool_S_split_ms']:.2f}"
        tok["SSHARED"] = f"{out['pool_S_shared_ms']:.2f}"
        tok["RT"] = f"{float(tok['SSHARED']) - float(tok['SSPLIT']):.2f}"     # from the printed values, so the page's subtraction holds
        tok["RATIO80"] = f1(float(tok["PSP80"]) / float(tok["PSH80"]))           # from the printed values
        for u in (0.8, 0.9):
            k = str(int(u * 100))
            for m, short in (("split", "SP"), ("shared", "SH")):
                v = [pt["latency_ms"]["p99"] for rr in p["repeats"] for pt in rr["points"] if pt["mode"] == m and pt["util_target"] == u]
                tok[f"{short}MIN{k}"], tok[f"{short}MAX{k}"] = f1(min(v)), f1(max(v))
        # the split / shared ratio within each repeat (the same repeat's two modes, at the same rate)
        rr = []
        for rep_ in p["repeats"]:
            g = {(pt["mode"], pt["util_target"]): pt["latency_ms"]["p99"] for pt in rep_["points"]}
            rr.append(g[("split", 0.8)] / g[("shared", 0.8)])
        tok["RATIOLO80"], tok["RATIOHI80"] = f1(min(rr)), f1(max(rr))
        gap = lambda m, k: (float(tok[f"PS{m}{k}"]) / float(tok[f"TS{m}{k}"]) - 1) * 100
        ks = ["50", "70", "80", "90", "95"]
        gs, gh = [gap("P", k) for k in ks], [gap("H", k) for k in ks]
        tok["GAPSPLO"], tok["GAPSPHI"] = f"{min(gs):.0f}", f"{max(gs):.0f}"
        tok["GAPSHLO"], tok["GAPSHHI"] = f"{min(gh[:4]):.0f}", f"{max(gh[:4]):.0f}"
        tok["GAPSH95"] = f"{-gh[4]:.0f}"
        th_sh95 = out["pool_theory"]["shared"][4]["p99_seeds"]
        tok["TSH95LO"], tok["TSH95HI"] = f1(min(th_sh95)), f1(max(th_sh95))
        import statistics as st_
        tok["TSH95SD"] = f1(st_.stdev(th_sh95))
        tok["TSH95SE"] = f1(st_.stdev(th_sh95) / len(th_sh95) ** 0.5)
        tok["POOLRATE"] = tok["PR80"]; tok["SP80"] = tok["PSP80"]; tok["SH80"] = tok["PSH80"]
        tok["LAGMAX"] = f1(max(v for kk, v in psm.items() if kk.endswith("send_lag_p99_ms")))
    for u, v in out["md1_p99_exact"].items():
        tok[f"MD1{int(float(u) * 100)}"] = f"{v:.1f}"
    tok["TIMERMEAN"] = f"{out['timer_mean_ms']:.2f}"
    tok["TIMERLO"], tok["TIMERHI"] = (f"{x:.2f}" for x in out["timer_mean_range"])
    tok["TIMERRATE"] = f"{0.95 * 1000 / float(tok['TIMERMEAN']):.0f}"
    tok["TIMERUTIL"] = f"{0.95 * S / float(tok['TIMERMEAN']) * 100:.1f}"
    lone = sorted(r["service"]["total"]["mean"] for r in kr0["repeats"])[1]   # a lone read's client time, mean, middle repeat
    out["lone_client_mean_ms"] = lone
    tok["LONE"] = f"{lone:.2f}"
    tok["LONEOUT"] = f"{lone - S:.2f}"
    tok["LAG30E"] = f"{out['send_lag_mean_ms']['even_0.3']:.2f}"
    tok["LAG50E"] = f"{out['send_lag_mean_ms']['even_0.5']:.2f}"
    tok["NL30"] = f"{out['even_p50_minus_lag']['0.3']:.2f}"
    tok["NL50"] = f"{out['even_p50_minus_lag']['0.5']:.2f}"
    out["tokens"] = tok
    os.makedirs(os.path.join(SRC, "out"), exist_ok=True)
    json.dump(out, open(os.path.join(SRC, "out", "l5.json"), "w"), indent=1)
    js = "// written by src/code/l5_theory.py from the world's numbers.json and src/runs/l5_*.json; do not edit by hand\nwindow.LQ=" + json.dumps(fig, separators=(",", ":")) + ";\n"
    open(os.path.join(SRC, "parts", "22_js_lq_data.js"), "w").write(js)


if __name__ == "__main__":
    main()
