"""python3 src/code/check_page.py: the prose numbers of lesson 5 against src/out/l5.json (written by l5_numbers.py).
Each check names a number as the page prints it and recomputes it from the runs; exit 1 on a mismatch or a number
not found on the page."""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "..", "out", "l5.json")))
page = open(os.path.join(HERE, "..", "..", "index.html")).read()
text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", page, flags=re.S)))
op = {x["rate"]: x for x in D["open"]}
bud = {(x["budget"], bool(x.get("off"))): x for x in D["budget"]}
B = D["bench"]
m = lambda x: x["median"]


def f(v, d=0):
    return f"{v:,.{d}f}"


ST = D.get("steps", {})
BK = sorted(D["backlog14"], key=lambda x: x["running_max"])[1:]     # the two repeats whose running count climbed
_P = ST["poisson18"]["by_prompts"]
CHECKS = [
    ("25 + 30 + 24 = 79 ms", "25 + " + f(D["steps_prompt_arith_ms"]) + " + 24 = " + f(_P["1"]["median_ms"]) + " ms"
     if all(23 <= ST[k]["by_prompts"]["1"]["median_ms"] - ST[k]["by_prompts"]["0"]["median_ms"] - D["steps_prompt_arith_ms"] <= 25 for k in ("poisson18", "even15"))
     and all(24 <= ST[k]["by_prompts"]["0"]["median_ms"] < 25.5 for k in ST) else "chain does not add up"),
    ("(a fit across patterns gives 20)", "(a fit across patterns gives " + f(D["steps_fit"]["per_share_ms"]) + ")"),
    ("prompts into 30% of the steps, Poisson arrivals spread them into 57%, evenly spaced arrivals into 88%, giving mean steps of 63, 70 and 75 ms", "prompts into " + f(ST["closed256"]["share_with_prompt"] * 100) + "% of the steps, Poisson arrivals spread them into " + f(ST["poisson18"]["share_with_prompt"] * 100) + "%, evenly spaced arrivals into " + f(ST["even15"]["share_with_prompt"] * 100) + "%, giving mean steps of " + ", ".join(f(ST[k]["mean_ms"]) for k in ("closed256", "poisson18")) + " and " + f(ST["even15"]["mean_ms"]) + " ms"),
    ("1,024 roughly halves the longest pause (93 against 168 ms) for 5.5% more on the document's first token (982 against 930 ms)", "1,024 roughly halves the longest pause (" + f(m(bud[(1024, False)]["gap_max"])) + " against " + f(m(bud[(2048, False)]["gap_max"])) + " ms) for " + f((m(bud[(1024, False)]["doc_ttft"]) / m(bud[(2048, False)]["doc_ttft"]) - 1) * 100, 1) + "% more on the document's first token (" + f(m(bud[(1024, False)]["doc_ttft"])) + " against " + f(m(bud[(2048, False)]["doc_ttft"])) + " ms)"),
    ("climbed to 210 and 241 of 256", "climbed to " + f(BK[0]["running_max"]) + " and " + f(BK[1]["running_max"]) + " of 256"),
    ("was 23 and 26 ms for the requests sent in the first 10 s, 47 and 52 ms", "was " + f(BK[0]["tpot_sent_0_10"]) + " and " + f(BK[1]["tpot_sent_0_10"]) + " ms for the requests sent in the first 10 s, " + f(BK[0]["tpot_sent_40_50"]) + " and " + f(BK[1]["tpot_sent_40_50"]) + " ms"),
    ("about 109 requests were inside on average, against 62 at 12", "about " + f(m(op[14]["L_gauges"])) + " requests were inside on average, against " + f(m(op[12]["L_gauges"])) + " at 12"),
    ("none 24 to 25 ms; one 79 ms; two 111 ms; three 142 ms", "none " + f(min(ST[k]["by_prompts"]["0"]["median_ms"] for k in ST)) + " to " + f(max(ST[k]["by_prompts"]["0"]["median_ms"] for k in ST)) + " ms; one " + f(ST["poisson18"]["by_prompts"]["1"]["median_ms"]) + " ms; two " + f(ST["poisson18"]["by_prompts"]["2"]["median_ms"]) + " ms; three " + f(ST["poisson18"]["by_prompts"]["3"]["median_ms"]) + " ms"),
    ("with three and with four first tokens took 153 and 154 ms", "with three and with four first tokens took " + f(ST["closed256"]["by_prompts"]["3"]["median_ms"]) + " and " + f(ST["closed256"]["by_prompts"]["4"]["median_ms"]) + " ms"),
    ("within 0.9 ms: mean step = 57.6 + 20.3", "within " + f(D["steps_fit"]["max_resid_ms"], 1) + " ms: mean step = " + f(D["steps_fit"]["intercept_ms"], 1) + " + " + f(D["steps_fit"]["per_share_ms"], 1)),
    ("give 16.2, 14.5 and 12.9 requests a second", "give " + ", ".join(f(ST[k]["req_s_from_tokens"], 1) for k in ("closed256", "poisson18")) + " and " + f(ST["even15"]["req_s_from_tokens"], 1) + " requests a second"),
    ("average about 14.5 ms a token; the second 16", "average about " + f(D["tpot_groups"]["first_group_tpot_ms"], 1) + " ms a token; the second 16"),
    ("hold none and average about 10.9 ms. The median of all 32, 12.7 ms", "hold none and average about " + f(D["tpot_groups"]["second_group_tpot_ms"], 1) + " ms. The median of all 32, " + f(D["tpot_groups"]["median_all_ms"], 1) + " ms"),
    ("went out from 5.0 to 8.1 s", "went out from " + f(min(D["tpot_groups"]["docs_sent_s"]), 1) + " to " + f(max(D["tpot_groups"]["docs_sent_s"]), 1) + " s"),
    ("done by 14.9 s", "done by " + f(D["tpot_groups"]["first_kept_end_s"], 1) + " s"),
    ("the seven later waves were each sent over 1.75 to 1.92 s", "the seven later waves were each sent over " + f(D["wave"]["closed64"]["later_span_min_s"], 2) + " to " + f(D["wave"]["closed64"]["later_span_max_s"], 2) + " s"),
    ("a median first token of 394 ms, at most 529", "a median first token of " + f(D["wave"]["closed64"]["later_ttft_p50"]) + " ms, at most " + f(D["wave"]["closed64"]["later_ttft_max"])),
    ("12.7 a second from 30 to 65 s at 15 sent", f(D["even_ceiling"]["median"], 1) + " a second from 30 to 65 s at 15 sent"),
    ("its waves fill 30% of the steps to the budget (3.5 prompts' worth each); mean step 63 ms", "its waves fill " + f(ST["closed256"]["share_with_prompt"] * 100) + "% of the steps to the budget (" + f(ST["closed256"]["prompts_per_prompt_step"], 1) + " prompts' worth each); mean step " + f(ST["closed256"]["mean_ms"]) + " ms"),
    ("1.8 prompts into 57% of the steps; mean step 70 ms", f(ST["poisson18"]["prompts_per_prompt_step"], 1) + " prompts into " + f(ST["poisson18"]["share_with_prompt"] * 100) + "% of the steps; mean step " + f(ST["poisson18"]["mean_ms"]) + " ms"),
    ("1.1 prompts into 88% of the steps; mean step 75 ms", f(ST["even15"]["prompts_per_prompt_step"], 1) + " prompts into " + f(ST["even15"]["share_with_prompt"] * 100) + "% of the steps; mean step " + f(ST["even15"]["mean_ms"]) + " ms"),
    ("a prompt's own arithmetic (30.3 ms)", "a prompt's own arithmetic (" + f(D["steps_prompt_arith_ms"], 1) + " ms)"),

    (f(m(bud[(16384, True)]["gap_max"])) + " ms", "917 ms"),
    (f(m(bud[(2048, False)]["gap_max"])) + " ms", "168 ms"),
    (f(m(bud[(2048, False)]["gap_p99"])) + " ms", "129 ms"),
    (f(m(bud[(512, False)]["doc_ttft"])) + " ms", "1,074 ms"),
    (f(m(bud[(1024, False)]["gap_max"])) + " ms", "93 ms"),
    (f(m(bud[(8192, False)]["gap_max"])) + " ms", "572 ms"),
    ("cost the document " + f(bud[(512, False)]["doc_extra_ms_per_extra_piece"], 1) + " ms at 512 and " + f(bud[(1024, False)]["doc_extra_ms_per_extra_piece"], 1) + " ms at 1,024", "cost the document 7.6 ms at 512 and 8.5 ms at 1,024"),
    (f(m(op[12]["ttft_p99"])) + " ms and " + f(m(op[12]["tpot_p99"]), 1) + " ms", "214 ms and 27.8 ms"),
    ("p99 TPOT " + f(m(op[14]["tpot_p99"])) + " ms", "p99 TPOT 52 ms"),
    (f(m(op[12]["tpot_p50"]), 1) + " ms at 12", "20.5 ms at 12"),
    ("p99s were 291, 511 and 1,675 ms", "p99s were " + ", ".join(f(v) for v in sorted(op[15]["ttft_p99"]["values"])[:2]) + " and " + f(max(op[15]["ttft_p99"]["values"])) + " ms"),
    (f(m(op[12]["good_req_s"]), 1) + " requests a second at 12", "11.5 requests a second at 12"),
    ("goodput fell to " + f(m(op[14]["good_req_s"]), 1), "goodput fell to 6.6"),
    ("1.4 s at 16 and 3.7 s at 18", f(m(op[16]["queue_wait_ms_little"]) / 1e3, 1) + " s at 16 and " + f(m(op[18]["queue_wait_ms_little"]) / 1e3, 1) + " s at 18"),
    ("p99 first token of 1,968 ms", "p99 first token of " + f(D["wave"]["closed64"]["ttft_p99"]) + " ms"),
    (f(D["wave"]["open_same_rate"]["ttft_p99"]) + " ms.", "295 ms."),
    ("4 of 1,800", f(m(D["co"]["closed"]["slow_1s"])) + " of 1,800"),
    ("63 of 1,800", f(m(D["co"]["open"]["slow_1s"])) + " of 1,800"),
    ("from 4 to 40", "from 4 to " + f(m(D["co_corrected"]["slow_1s"]))),
    ("228 ms to 2.3 s", f(m(D["co"]["closed"]["e2e_p99"])) + " ms to " + f(m(D["co_corrected"]["p99"]) / 1e3, 1) + " s"),
    (f(B["default_inf"]["median_ttft_ms"]) + " ms", "11,765 ms"),
    (f(B["closed64"]["p99_ttft_ms"]) + " ms", "1,962 ms"),
    (f(B["poisson12"]["p99_ttft_ms"]) + " ms", "204 ms"),
    ("4.1 times", f(B["seed0_first"]["median_ttft_ms"] / B["seed0_again"]["median_ttft_ms"], 1) + " times"),
    ("87.5%", f(B["seed0_again"]["hits"] / B["seed0_again"]["queries"] * 100, 1) + "%"),
    ("10.7 ms at 12 a second and 11.0 ms at 16", f(m(D["short"]["12"]["tpot_p50"]), 1) + " ms at 12 a second and " + f(m(D["short"]["16"]["tpot_p50"]), 1) + " ms at 16"),
    ("at least 363 ms", "at least " + f(op[12]["prefill_share_floor"] * 1000) + " ms"),
    ("17.6 ms. Measured: 20.5 ms, so this floor explains 86%", f(op[12]["tpot_floor_ms"], 1) + " ms. Measured: " + f(m(op[12]["tpot_p50"]), 1) + " ms, so this floor explains " + f(op[12]["tpot_floor_share_of_measured"] * 100) + "%"),
    ("only 77% at 14 (23.1 against 30.0)", "only " + f(op[14]["tpot_floor_share_of_measured"] * 100) + "% at 14 (" + f(op[14]["tpot_floor_ms"], 1) + " against " + f(m(op[14]["tpot_p50"]), 1) + ")"),
    ("54 to 60% beyond", f(min(op[r]["tpot_floor_share_of_measured"] for r in (15, 16, 18)) * 100) + " to " + f(max(op[r]["tpot_floor_share_of_measured"] for r in (15, 16, 18)) * 100) + "% beyond"),
    ("completed 13.4 to 14.25 a second", "completed " + f(D["capacity_mid40"]["min"], 1) + " to " + f(D["capacity_mid40"]["max"], 2) + " a second"),
    ("sent 13.6, 15.0 and 15.4 requests a second", "sent " + ", ".join(f(v, 1) for v in sorted(op[15]["realised_rates"])[:2]) + " and " + f(max(op[15]["realised_rates"]), 1) + " requests a second"),
    ("p99 first token 71 ms instead of 214, p99 TPOT 19.0 ms instead of 27.8", "p99 first token " + f(m(D["even"]["12"]["ttft_p99"])) + " ms instead of " + f(m(op[12]["ttft_p99"])) + ", p99 TPOT " + f(m(D["even"]["12"]["tpot_p99"]), 1) + " ms instead of " + f(m(op[12]["tpot_p99"]), 1)),
    ("about 59 requests in flight throughout, instead of swinging between 41 and 103", "about " + f(m(D["even"]["12"]["running_20_40"])) + " requests in flight throughout, instead of swinging between " + f(op[12]["running_minmax_20_60"][0]) + " and " + f(op[12]["running_minmax_20_60"][1])),
    ("at 14, 17% of requests met both targets instead of 50%", "at 14, " + f(m(D["even"]["14"]["good_share"]) * 100) + "% of requests met both targets instead of " + f(m(op[14]["good_share"]) * 100) + "%"),
    ("held at 124 to 131 for 15 s, then climbed to about 184", "held at " + f(D["even"]["14"]["running_25_40"][0]) + " to " + f(D["even"]["14"]["running_25_40"][1]) + " for 15 s, then climbed to about " + f(m(D["even"]["14"]["running_55_60"]))),
    ("the queue reached 74 waiting and the p99 first token 5.7 s", "the queue reached " + f(m(D["even"]["15"]["waiting_max"])) + " waiting and the p99 first token " + f(m(D["even"]["15"]["ttft_p99"]) / 1e3, 1) + " s"),
    ("Evenly spaced: 71, 162 and 5,720 ms", "Evenly spaced: " + ", ".join(f(m(D["even"][k]["ttft_p99"])) for k in ("12", "14")) + " and " + f(m(D["even"]["15"]["ttft_p99"])) + " ms"),
    ("after 2.1 s, about 130 ms for each step", "after " + f(D["wave"]["closed64"]["first_wave_ttft_max"] / 1e3, 1) + " s, about " + f(round(D["wave"]["closed64"]["ms_per_step"], -1)) + " ms for each step"),
    ("All 36 of the closed loop's requests over 1 s", "All " + f(D["wave"]["closed64"]["over_1s_in_first_wave"]) + " of the closed loop's requests over 1 s"),
    ("the p99 first token was 528 ms", "the p99 first token was " + f(D["wave"]["closed64"]["later_ttft_p99"]) + " ms"),
    ("120, 127 and 121 ms", ", ".join(f(s["first5"][0]["client_ttft_ms"]) for s in D["cold"][:2]) + " and " + f(D["cold"][2]["first5"][0]["client_ttft_ms"]) + " ms"),
]
bad = 0
for printed, computed in CHECKS:
    if printed != computed:
        bad += 1; print("MISMATCH", repr(printed), "computed", repr(computed))
    elif printed not in text:
        bad += 1; print("NOT ON PAGE", repr(printed))
print(f"check_page: {len(CHECKS)} checks, {bad} problems")
sys.exit(1 if bad else 0)
