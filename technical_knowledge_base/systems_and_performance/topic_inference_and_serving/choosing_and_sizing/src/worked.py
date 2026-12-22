"""The Reading tab's computed numbers: the worked problem of section 2, the day's bill of section 4, and the lever figure's ratios.
Inputs: the lessons' own run files and printed numbers, the hourly page views in the SWE course, prices.json. No measurement here.
The fp8 rate: 12 x the gain in tokens (an estimate) until runs/l13_fp8_open.json is there with all its rates; then the highest rate that
held the promise in every repeat. Every sentence that depends on it is written here (W["t"]) and placed by build.sh as [w:key].
Run: python3 worked.py   writes worked.json and parts/22_js_isz_data.js"""
import json, math, re, statistics as st
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parents[1]; KB = H.parents[3]
J = lambda p: json.loads((C / p).read_text())
N = {k: v["value"] for k, v in J("src/world/numbers.json").items() if isinstance(v, dict) and "value" in v}
PR = json.loads((H / "prices.json").read_text())
med = lambda f, c, *k: st.median(r["summary"][k[0]] if len(k) == 1 else r["summary"][k[0]][k[1]] for r in (J(f).get("sweep") or J(f))[c]["repeats"])
MG = "distributed_and_disaggregated_serving/src/runs/"; Q8 = "quantization_for_serving/src/runs/"

# ---- section 2: from a promise to a number of cards. Every step uses the rounded number the page prints ----
W = {}
day, P, O, hold = 2_000_000, 512, 256, 12              # requests a day; the course's load; lesson 5: 12 a second hold 500 ms and 30 ms
card = PR["card"]["usd_per_hour"]
wiki = json.loads((KB / "engineering_foundations/topic_swe_and_system_design/capacity_planning_and_performance/src/inputs/wiki_hourly.json").read_text())["projects"]["de.wikipedia"]
utc = wiki["shape_utc"]; shape = [utc[(h - 2) % 24] for h in range(24)]        # German summer time is UTC+2
W["avg"] = round(day / 86400, 1); W["peak_factor"] = round(max(shape), 2); W["peak"] = round(W["avg"] * W["peak_factor"], 1)
W["peak_hour"] = shape.index(max(shape)); W["low"] = round(W["avg"] * min(shape), 1); W["low_hour"] = shape.index(min(shape))
W["bf_need"] = round(W["peak"] / hold, 1); W["bf_copies"] = math.ceil(W["peak"] / hold)
one, fp = round(N["vllm.sweep.c256.out_tok_s"]), round(med(Q8 + "q8_fp8.json", "256", "out_tok_s"))
W["fp_gain"] = round(fp / one, 2); W["fp_est"] = W["fp_hold"] = round(hold * W["fp_gain"], 1)
RUN = H / "runs/l13_fp8_open.json"; RATES = (12, 14, 16, 18, 20, 22); lv = json.loads(RUN.read_text())["levels"] if RUN.exists() else {}
MEASURED = all(str(r) in lv for r in RATES); miss = None
if MEASURED:
    good = []
    for r in RATES:
        if not lv[str(r)]["holds"]: miss = r; break
        good.append(r)
    assert good, "fp8 held no rate: read the run before you write a word"
    W["fp_hold"] = good[-1]
W["fp_measured"] = MEASURED
W["fp_need"] = round(W["peak"] / W["fp_hold"], 1); W["fp_copies"] = math.ceil(W["peak"] / W["fp_hold"])
W["bf_cards"], W["fp_cards"] = W["bf_copies"] + 1, W["fp_copies"] + 1             # one spare
W["left"] = round((W["fp_cards"] - 1) * W["fp_hold"], 1)
W["mtok"] = day * (P + O) / 1e6; W["mout"] = day * O / 1e6
for k in ("bf", "fp"):
    d = W[k + "_cards"] * card * 24; W[k + "_day"] = round(d, 1); W[k + "_blend"] = round(d / W["mtok"], 3); W[k + "_out"] = round(d / W["mout"], 2)
W["fp_hour"] = round(W["fp_cards"] * card, 2); W["month"] = round(W["fp_day"] * 30)
W["used"] = round(100 * W["avg"] / (W["fp_cards"] * W["fp_hold"]))
# ---- section 4: the same day, hour by hour; copies follow the hour's rate, with one spare ----
rate = [W["avg"] * s for s in shape]
follow = [math.ceil(r / W["fp_hold"]) + 1 for r in rate]
W["auto_hours"] = sum(follow); W["auto_day"] = round(sum(follow) * card, 1); W["fixed_hours"] = 24 * W["fp_cards"]
W["auto_save"] = round(100 * (1 - sum(follow) / W["fixed_hours"]))
W["api"] = []
for a in PR["api"]:
    m = P * a["in"] + O * a["out"]                      # dollars per million requests
    W["api"].append(dict(a, per_m=round(m, 2), day=round(m * day / 1e6, 1), blend=round(m / (P + O), 3), even=round(W["fp_day"] / m, 2)))
W["full_per_m"] = round(card * 24 / (W["fp_hold"] * .0864), 1)   # one fp8 card kept at the promise's edge all day: dollars per million requests
W["batch_rate"] = round(fp / O, 1); W["batch_per_m"] = round(card * 24 / (W["batch_rate"] * .0864), 1)   # as batch work: lesson 8's 256 users in a loop, no promise
for a in PR["also"]: W.setdefault("also", []).append(round((P * a["in"] + O * a["out"]) * day / 1e6))
nine = W["api"][1]["per_m"]; W["least"] = math.ceil(W["peak"] / W["fp_copies"] * 10) / 10          # the rate below which this many copies no longer do
wins = [n for n in range(1, 401) if ((math.ceil(n * 1e4 / 86400 * W["peak_factor"] / W["fp_hold"]) + 1) * card * 24) < nine * n / 100]   # requests a day, in 10,000s
W["resized"] = [[n / 100, next(m for m in range(n, 402) if m not in wins) / 100 - .01] for n in wins if n - 1 not in wins]   # from, to (million a day) with the cards resized
# ---- section 1: each lever against the plain card (bf16, vLLM's defaults), one user and 256 ----
b1, b256 = med(MG + "mg_one.json", "c1", "out_tok_s"), med(MG + "mg_one.json", "c256", "out_tok_s")
s1, s256 = N["vllm.sweep.c1.out_tok_s"], N["vllm.sweep.c256.out_tok_s"]
r2 = lambda x: round(x, 2)
def two(f, c1, c2, a, b): return [r2(med(f, c1, "out_tok_s") / a), r2(med(f, c2, "out_tok_s") / b)]
L = dict(batch=[1.0, r2(s256 / s1)], fp8=two(Q8 + "q8_fp8.json", "1", "256", s1, s256), awq=two(Q8 + "q8_awq.json", "1", "256", s1, s256),
         rep=[1.0, r2(med(MG + "mg_rep2.json", "c256", "out_tok_s") / b256)], tp=two(MG + "mg_tp2.json", "c1", "c256", b1, b256),
         pp=two(MG + "mg_pp2.json", "c1", "c256", b1, b256), pd=two(MG + "mg_pdsweep.json", "c1", "c256", b1, b256),
         eagle=[1.70, 0.51], edit=[3.04, 0.89], sgl=[r2(104 / 102), r2(4219 / 4128)],            # lessons 10 and 7, as printed there
         room=r2(403 / 56), prefix=9.17, chunk=r2(917 / 168), pause=r2(172 / 19))
# lesson 12: every number is the text its own page prints (its src/out/l12.json); the spread over repeats is from its runs, with its own rule:
# the rerun of repeat 0 (fl_route_first) replaces the disturbed one
F12 = J("llm_serving_in_production/src/out/l12.json")["fill"]; R12 = "llm_serving_in_production/src/runs/"
cell = lambda k: re.findall(r'<td class="n">(.*?)</td>', F12[k])
lora = {n: v for n, v in re.findall(r'<tr><td>(.*?)</td><td class="n">.*?</td><td class="n">(.*?)</td></tr>', F12["lo_rows"])}
def spread(rule):
    x = [J(R12 + "fl_route_first.json")["own"][rule][0]] + J(R12 + "fl_route.json")["own"][rule][1:]; v = [r["kept"]["ttft_p50"] for r in x]
    return " to ".join(f"{z:.0f} ms" if z < 1000 else f"{z / 1000:.1f} s" for z in (min(v), max(v)))
W["l12"] = dict(rr_hit=F12["rt_own_rr_hit"], cache_hit=F12["rt_own_cache_hit"], rr_p50=F12["rt_own_rr_p50"], cache_p50=F12["rt_own_cache_p50"], sh_cache_p50=F12["rt_sh_cache_p50"], sh_score_p50=F12["rt_sh_score_p50"],
    util=F12["ut_low"], util_rate=F12["ut_low_rate"], start_warm=F12["cs_mem_total"], start_first=F12["cs_first_total"], wake=F12["cs_wake"], run_p99=cell("rp_running_row")[2], wait_p99=cell("rp_waiting_row")[2],
    term_cut=cell("st_term_row")[0], drain_cut=cell("st_drain_row")[0], lora8=lora["8 adapters, all on the card"], lora32=lora["32 adapters, 8 places on the card"], bill_full=F12["bill_full"], bill_knee=F12["bill_knee"], bill_day=F12["bill_day"])
h0, h1 = (int(W["l12"][k].rstrip("%")) for k in ("rr_hit", "cache_hit")); L["route"] = r2((100 - h0) / (100 - h1))
# ---- the sentences that move with the fp8 rate ----
word = lambda n: "no one two three four five six seven eight".split()[n]; Word = lambda n: word(n).capitalize()
c, n4, hd = W["fp_copies"], W["fp_cards"], f'{W["fp_hold"]:g}'; per_cheap = W["api"][0]["per_m"]; SIM = json.loads((H / "sim/out/fp8_open.json").read_text())["fp8"]["holds"]
PLAN = round(json.loads((H / "plan/out/desk.json").read_text())["ceiling"]["fp8"]["inside"], 1)
est = "" if MEASURED else " (an estimate)"
# under 10% apart is "about level": the runs sent 19.2, 19.4 and 20.6 requests a second when asked for 20, so the gap is 3 to 6%
cmp_ = lambda a, b: "comes out about level, a few percent " + ("dearer" if a > b else "cheaper, and only if it never has an empty second") if abs(a / b - 1) < .1 else f"comes out {round(100 * abs(a / b - 1))}% {'dearer' if a > b else 'cheaper, if it never has an empty second'}"
band = W["resized"]; first = f"{band[-1][0]:.2f} million requests a day"
more = "".join(f", and in a band from {a:.2f} to {b:.2f} million, which {word(math.ceil(a * 1e6 / 86400 * W['peak_factor'] / W['fp_hold']) + 1)} cards still carry" for a, b in band[:-1])
saved = W["bf_cards"] - n4; need = W["peak"] / W["fp_hold"]; need = f"{need:.2f}" if round(need, 1) == int(round(need, 1)) else f"{need:.1f}"
W["t"] = dict(hold=hd, day=f'{W["fp_day"]:.1f}', day0=f'{W["fp_day"]:.0f}', blend=f'{W["fp_blend"]:.3f}', out=f'{W["fp_out"]:.2f}', cards=str(n4), Cards=Word(n4), copies=word(c), used=str(W["used"]), fixed_hours=str(W["fixed_hours"]),
    step4=("<b>Fewer bytes first.</b> " + (
        f'In fp8 the card held the promise at {hd} a second in all three repeats' + (f', and in none at {miss}; between the two we measured nothing' if miss else ', the most we tried') + f'. 44.4 &divide; {hd} = {need}, so {c} cop{"ies" if c > 1 else "y"}; {word(c)} are enough down to {W["least"]:g} a second each. Scaling 12 by the gain in tokens (6,246 &divide; 4,128 = 1.51) would have said {W["fp_est"]:g}, {"about a tenth low" if abs(W["fp_est"] / W["fp_hold"] - .905) < .02 else "not the same"}: run it, do not scale it. (Both rates are the last step that held.)'
        if MEASURED else
        f'In fp8 the card makes 6,246 &divide; 4,128 = 1.51 times the tokens. If the promise holds in proportion, 12 &times; 1.51 = {hd} a second, and 44.4 &divide; {hd} = {need}, so {c} copies. <i>An estimate: we did not run fp8 with random arrivals.</i> This page\'s simulator says {SIM}, its planner {PLAN:g}. Three copies are enough as long as one holds {W["least"]:g} a second; below that it takes a fifth card. Test it before you buy.')),
    step5=f'<b>One spare.</b> {n4} cards. If one dies in the busy hour, {word(c)} still carry {W["left"]:g} a second, {W["left"] / W["peak"]:.2f} times what that hour needs. The spare also covers a new copy\'s start.',
    step6=f'<b>The bill.</b> {n4} &times; 1.39 dollars &times; 24 hours = {W["fp_day"]:.1f} dollars a day, for 2 million &times; 768 = 1,536 million tokens: <b>{W["fp_blend"]:.3f} dollars per million</b>, prompts and answers together.',
    without=f'Without step 4 the answer is {W["bf_cards"]} cards and {W["bf_blend"]:.3f} dollars. ' + (f'Fewer bytes saved {word(saved)} card{"s" if saved > 1 else ""} in {word(W["bf_cards"])}.' if saved else 'Here fewer bytes saved no card; they bought room for a busier hour.'),
    follow=f'For each hour, the copies it needs plus the spare: {min(follow)} cards at night, {max(follow)} in the busiest hour{"s" if follow.count(max(follow)) > 1 else ""}, {W["auto_hours"]} card-hours, {W["auto_day"]:.1f} dollars. That is {W["auto_save"]}% less, if copies start in time',
    fuller=f'It depends on whether anybody waits. <i>Inside the promise</i>, one fp8 card kept at {hd} requests a second{est} all day costs {W["full_per_m"]:.1f} dollars per million requests. The cheapest API asks {per_cheap:.1f}, so the card {cmp_(W["full_per_m"], per_cheap)}. <i>As batch work</i>, with no promise, fp8 finished {W["batch_rate"]:g} a second ([[L8#q8-w8]]): {W["batch_per_m"]:.1f} dollars, and the card {"wins" if W["batch_per_m"] < per_cheap else "still loses"}.',
    turn=f'Take the 9B at DeepInfra, {nine:.1f} dollars per million requests. {Word(n4)} cards that you never resize pay from {W["api"][1]["even"]:.2f} million requests a day. Resized to the load by section 2\'s rule, your cards pay from {first}{more}.',
    also=f'The market is wider than two prices. On the same day DeepInfra sold the 9B to requests that can wait for {W["also"][0]} dollars, and OpenRouter listed another provider at {W["also"][1]}, and at {W["also"][2]} in its cut-price &ldquo;flex&rdquo; class. ' + ("Only the last is below our bill." if W["also"][2] < W["fp_day"] < min(W["also"][:2]) else "Hold each against our " + f'{W["fp_day"]:.0f}.'),
    fig4=f'In fp8 the lines stand {hd} apart{est}. <b>The {["", "first", "second", "third", "fourth", "fifth"][c]} clears it.</b>',
    fig5=f'With a spare, {word(c)} copies still clear the day after one has died.', fig6=f'{Word(n4)} cards, all day: <b>{W["fp_day"]:.1f} dollars</b>. The empty space above the bars is paid for too.',
    fig7=f'One user alone is fast enough, and the busy hours are crowded. So the bill stays at {word(n4)} plain fp8 copies.')
W["t"] |= {"l12_" + k: v for k, v in W["l12"].items()} | dict(l12_rr_spread=spread("rr"), l12_cache_spread=spread("cache"), fig_route=f'{100 - h0}% of prompt tokens had to be read when dealt in turn, {100 - h1}% when the router followed the cache.')
DK = json.loads((H / "plan/out/desk.json").read_text()); err = {r["name"]: round(100 * (r["fitted"]["tok"] / r["meas"]["tok"] - 1)) for r in DK["rows"]}
sp = [v for k, v in err.items() if "tensor" in k and ", 1 user" not in k]; f8 = [v for k, v in err.items() if "fp8" in k and "256" not in k]; tc = [v for k, v in err.items() if "two copies" in k]
W["t"]["planner"] = f'Two copies: within {max(map(abs, tc))}%. Fp8, after fitting one run: up to {-min(f8)}% too low. A split model with a crowd: {min(sp)} to {max(sp)}% too high, and we cannot explain it'
W["t"]["run"] = "" if not MEASURED else (f' The fp8 rate: vLLM 0.35.0, lesson 8\'s server and lesson 5\'s test (random arrivals for about 60 s, three repeats, middle values). As there, the rate is the one we asked for: at {hd} the card finished {lv[hd]["served_req_s"]["median"]:.1f} a second over the whole run, its last answers included. At {hd}: 99 of 100 first tokens within {lv[hd]["ttft_p99_ms"]["median"]:.0f} ms, 99 of 100 answers within {lv[hd]["tpot_p99_ms"]["median"]:.1f} ms a token.'
    + (f' At {miss}: {lv[str(miss)]["ttft_p99_ms"]["median"]:,.0f} ms and {lv[str(miss)]["tpot_p99_ms"]["median"]:.1f}, with {lv[str(miss)]["running_max"]["median"]:.0f} requests running, vLLM\'s cap, and up to {lv[str(miss)]["waiting_max"]["median"]:.0f} waiting. The cache was not what ran out: 351,232 tokens (lesson 8\'s start had 342,016), and 256 full requests need 196,608. We did not separate the longer steps from the queue.' if miss else "") + f' The page\'s simulator had said {SIM}, its planner {PLAN:g}. <code>src/runs/l13_fp8_open.py</code>.')
W["levers"] = L; W["follow"] = follow; W["shape"] = [round(s, 4) for s in shape]
(H / "worked.json").write_text(json.dumps(W, indent=1) + "\n")
(H / "parts/22_js_isz_data.js").write_text("// written by worked.py: the lever ratios, the worked problem and the day's bill\nwindow.ISZ=" + json.dumps(W | {"t": {k: v for k, v in W["t"].items() if k.startswith("fig")}}, separators=(",", ":")) + ";\n")
if __name__ == "__main__": print(json.dumps(W, indent=None))
