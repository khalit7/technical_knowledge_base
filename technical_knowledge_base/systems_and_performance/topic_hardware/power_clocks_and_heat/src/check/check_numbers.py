"""check_numbers.py: the numbers the Reading tab writes by hand must match out/l7_numbers.json (written by lesson_numbers.py).
usage: python3 -B check/check_numbers.py   (from src/, after bash build.sh)
"""
import json, os, re, html
HERE = os.path.dirname(os.path.abspath(__file__))
N = json.load(open(os.path.join(HERE, "..", "out", "l7_numbers.json")))
s = open(os.path.join(HERE, "..", "..", "index.html")).read()
a, b = s.index('id="t-read"'), s.index('id="t-adv"')
t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", s[a:b], flags=re.S)))
t = re.sub(r"\s+", " ", t)
f0 = lambda v: f"{round(v):,}"
want = []
for r in [x for x in N["data"] if x["key"] not in ("random_0.25", "random_0.75")]:  # those two rows are in Advanced, A1
    want += [f0(r["w"]) + " W", f0(r["mhz"]) + " MHz", f"{r['tflops']:.1f}"]
I, C, V, W = N["idle"], N["cap"], N["vf"], N["warm"]
want += [f"{I['ready_w']} W", f"{I['deep_w']} W", f"{I['mid_w']:.0f} W", f"{C['hi_w']} W", f"{C['lo_tflops']}", f"{C['hi_tflops']}",
         f"{C['pj_hi']:.2f} pJ", f"{C['pj_lo']:.2f} pJ", f"{C['watts_pct']}%", f"{C['speed_pct']}% of the speed", f"{C['pj_pct']}%",
         f"{V['clock_pct']}%", f"{V['power_pct']}%", f"{V['dyn0']} to {V['dyn1']} W", f"{N['k_fit']:.1f}", f"{N['k_range'][0]} to {N['k_range'][1]}",
         f"{W['fan30_w0']} to {W['fan30_w1']} W", f"{W['end_temp']} C", f"{N['counters']['capped_h']} hours", f"{N['tok_ratio_1_256']} times less",
         f"{N['tok_ratio_dec_pre']} times less", f"{N['b1_ready_share_pct']}%", f"{N['k90_range'][0]} to {N['k90_range'][1]}", "272 nJ", "226 nJ",
         f"{N['b1_pj_l6']} pJ", f"{N['b1_gflop_l6']} GFLOP", f"{N['tok_dram_w']} W", f"{N['tok_rest_w']} W", f"{N['tok_gbps']} GB/s",
         f"{N['l3_pj_less_idle']} pJ", f"{N['tok7_gbps']:,} GB/s",
         f"{N['zhao_curve_slow_pct'][0]} to {N['zhao_curve_slow_pct'][1]}%", f"{N['zhao_cut_pct'][0]} to {N['zhao_cut_pct'][1]}%", f"= {N['h100_clock_factor']}", f"gives {N['k_less_ready']}", f"{N['tok7_dram_w']} W", f"{N['tok7_gap_w']} W gap", f"{N['vf_pj_up_pct']}% more energy"] + [f"{x['pj']:.2f} pJ" for x in N["vf_rows"]] + [f"{x['tflops']:.1f}" for x in N["vf_rows"]] + [
         f"{V['v_pct_none']} to {V['v_pct_hot']}%", f"{V['hot_gap_w']} W", f"{V['ready_temp']} C", f"{V['duty_temp']} C"]
for r in N["tokens"]:
    want.append(f0(r["tps"]))
for p in N["pub"]:
    want.append(f"{p['pj']:.2f}")
for x in N["limit"]:
    want += [f0(x["w"]) + " W", f0(x["mhz"]) + " MHz"]
bad = [w for w in want if w not in t]
print(f"check_numbers: {len(want)} numbers, {len(bad)} missing" + ("".join("\n  missing: " + b for b in bad)))
raise SystemExit(1 if bad else 0)
