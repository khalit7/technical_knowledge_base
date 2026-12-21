"""check_page.py: the numbers lesson 4's Reading tab prints, against ../out/l4.json (written by l4_numbers.py from the runs).
Each check formats a value from l4.json the way the page prints it and looks for it in the Reading tab's visible text.
usage: python3 src/code/check_page.py   (after bash src/build.sh); exit status 1 on a problem.
"""
import html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
O = json.load(open(os.path.join(SRC, "out", "l4.json")))
s = open(os.path.join(SRC, "..", "index.html")).read()
a, b = s.index('id="t-read"'), s.index('id="t-adv"')
t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s[a:b], flags=re.S)
t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def f(v, d=0):                                     # half-up, as the page rounds
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{q:,.{d}f}"


L = {v["n"]: v for v in O["fit"]["levels"]}
ch, fp, pf, ev = O["chat"], O["fp8"], O["prefix"], O["evict"]
E2 = {r["n"]: r for r in O["evict2"]}
toy = O["toy"]["same_memory"]
want = [
    f(O["desk"]["room"]), f(O["desk"]["kv_gib"], 2), f(O["desk"]["blocks"]), f(O["desk"]["usable_blocks"]),
    f(ch["contig_used"] * 100, 1) + "%", f(ch["contig_waste"] * 100, 1) + "%", f(ch["paged_used"] * 100, 1) + "%",
    f(ch["paged_waste"] * 100, 1) + "%", "hold " + str(ch["contig_fit_whole"]) + " such", "hold only " + str(ch["contig_fit_whole"]),
    f(ch["used_at_1024"] * 100) + "% of the room would be used (and " + str(ch["cut_at_1024"]) + " answers", "with 2,048, " + f(ch["used_at_2048"] * 100) + "%", f(ch["paged_fit"]), f(ch["prompt_mean"]), f(ch["answer_mean"]),
    f(ch["answer_median"]), f(ch["total_mean"]), f(ch["kv_max"] * 100, 1) + "%", f(ch["blocks_mean"], 1),
    f(ch["last_block_waste_mean"]) + " empty positions",
    f(O["fit"]["room"]), f(O["fit"]["blocks"]), f(O["fit"]["usable"]), str(O["fit"]["fit_calc"]), f(O["fit"]["kv_gib"], 2),
    "296: " + f(L[296]["preempt"]), "320: " + f(L[320]["preempt"]), "384: " + f(L[384]["preempt"]),
    f(L[292]["stall_median_ms"] / 1000, 1) + " s", f(L[320]["stall_median_ms"] / 1000, 1) + " s",
    f(L[320]["stall_max_ms"] / 1000, 1) + " s", f(L[384]["stall_median_ms"] / 1000, 1) + " s",
    f(L[384]["stall_max_ms"] / 1000, 1) + " s", f(L[291]["tok_s"]), f(L[292]["tok_s"]), f(L[384]["tok_s"]),
    f((1 - L[292]["tok_s"] / L[291]["tok_s"]) * 100, 1) + "%", f((1 - L[384]["tok_s"] / L[291]["tok_s"]) * 100, 1) + "%",
    f(L[292]["dur"] - L[291]["dur"], 2) + " s", f(L[256]["tpot"], 1) + " ms", f(L[280]["tpot"], 1) + " ms",
    f(O["cap512"]["tok_s"]), f(O["cap512"]["c256_tok_s"]), f(O["cap512"]["loss"] * 100, 1) + "% fewer", str(int(O["cap512"]["preempt"])),
    str(int(O["cap512"]["running_max"])), f(O["cap512"]["gap_max"] / 1000, 1) + " s",
    f(fp["room"]), f(fp["blocks"]), f(fp["room_ratio"], 2), f(fp["kv_gib"], 2), f(fp["fit384_tok_s"]), f(fp["c512_tok_s"]),
    f(fp["one_tpot"], 2) + " ms",
    f(pf["off_c1"]["ttft"], 1) + " ms", f(pf["on_c1"]["ttft"], 1) + " ms", f(pf["off_c16"]["ttft"], 1) + " ms",
    f(pf["on_c16"]["ttft"], 1) + " ms", f(pf["c1_speedup"], 2), f(pf["c16_speedup"], 2), f(pf["c16_gain"], 2),
    f(pf["c1_gain"], 2), f(pf["on_c16"]["req_s"], 2), f(pf["off_c16"]["req_s"], 2), f(pf["on_c16"]["tpot"], 1) + " ms",
    f(pf["off_c16"]["tpot"], 1), f(pf["on_c1"]["hit"] * 100, 2) + "%", f(pf["on_c16"]["hit"] * 100, 2) + "%",
    f(O["hash"]["share_of_prompt_from_cache_mean"] * 100, 1) + "%", f(O["hash"]["tokens_shared_by_all_questions"]) + " tokens", str(O["hash"]["tokens_shared_by_all_questions"] - 2048) + " shared tokens after",
    f(O["hash"]["hit_c1_calc"] * 100, 1) + "%", f(O["hash"]["hit_c16_calc"] * 100, 1) + "%",
    "after " + f(O["evict2_A"]) + " ms", f(O["evict2_B"], 1) + " ms", f(O["evict2_A"] - O["evict2_B"]) + " ms the desk", f(ev["filler_kv_max"] * 100) + "%",
    f(E2[232]["blocks"]), f(E2[240]["blocks"]), f(E2[128]["blocks"]),
    f(O["pub"]["l70_users_8k"], -1).rstrip("0") if False else "about " + f(O["pub"]["l70_users_8k"]) + " users", f(O["pub"]["l70_room_tokens_fp8"] / 1e6, 1) + " million", f(O["pub"]["l70_resident_fp8_table_gb"], 1) + " to " + f(O["pub"]["l70_resident_bf16_table_gb"], 2) + " GB", "reads " + f(O["pub"]["l70_fp8_weights_gb"], 1) + " GB",
    f(toy["slots_16x1024"]["tok_s"]), f(toy["pages_256x64"]["tok_s"]), f(toy["pages_64x64"]["tok_s"]),
    f(toy["pages_256x64"]["running_mean"], 1), f(toy["slots_16x1024"]["running_mean"], 1),
    str(toy["pages_256x64"]["running_max"]), str(toy["pages_64x64"]["running_max"]),
    str(toy["pages_256x64"]["preemptions"]), str(toy["pages_64x64"]["preemptions"]),
    f(toy["slots_16x1024"]["first_token_wait_median_ms"] / 1000, 1) + " s",
    f(toy["pages_256x64"]["first_token_wait_median_ms"] / 1000, 2) + " s",
    f(O["pause292"]["free_at_704"]) + " are free", "last " + str(O["pause292"]["left"]) + " tokens",
    "about " + str(O["pause292"]["wait_steps"]) + " steps", f(O["pause292"]["late_step_ms"], 1) + " ms, the median gap", "about " + f(O["pause292"]["wait_calc2_s"], 1) + " s (calculated)", f(O["pause292"]["alone_calc2_s"], 2) + " s (calculated)", "about step " + str(O["pause292"]["pre_step"]), "step " + str(O["pause292"]["first_done"]), "take " + str(O["pause292"]["admit_steps_int"]) + " steps", f(O["pause292"]["longer_s"], 2) + " s longer than the wave of 291",
    f(max(O["pause292"]["after_last_other_s"]), 2) + " s after the last", f(O["roof280_calc_ms"], 1) + " ms (calculated)", f(L[256]["tok_s"]),
    f(O["mem"]["device"], 2) + " GiB (the card", f(O["mem"]["cap"], 2) + " GiB", f(O["mem"]["free_after"], 2) + " GiB free", f(O["mem"]["committed"], 2) + " GiB already committed", "= " + f(O["mem"]["non_kv"], 2) + " GiB", "its largest step: " + f(O["mem"]["kept"], 2) + " GiB", "= " + f(O["mem"]["budget"], 2) + " GiB",
    f(O["mem"]["kept512"], 2) + " GiB kept for activations instead of " + f(O["mem"]["kept"], 2), f(O["mem"]["non_kv512"] - O["mem"]["non_kv"], 2) + " GiB more outside the cache, " + f(O["mem"]["non_kv512"], 2), "= " + f(O["mem"]["budget512"], 2) + " GiB",
    "128 to 129 running", f(O["filler_gauges"]["running_max"]) + " at most", "up to " + f(O["filler_gauges"]["waiting_max"]) + " waited", f(O["filler_gauges"]["kv_peak"] * 100, 1) + "% of 3,695", f(O["filler_gauges"]["kv_peak_blocks"]) + " blocks, about 132",
    "about " + f(O["mem"]["whole"]) + " whole blocks", str(O["mem"]["pieces"]) + " &times; 16".replace("&times;", "×"), "about " + f(O["mem"]["whole512"]) + " whole blocks", str(O["mem"]["pieces512"]) + " × 16", "is " + f(O["mem"]["gb14_in_gib"], 2) + " GiB",
    str(O["toy_control"]["pages_256x64"]["differ"]) + " of the 256", str(O["toy_control"]["pages_256x64"]["differ_and_preempted"]) + " belonged to preempted", str(O["toy_control"]["pages_256x64"]["differ_not_preempted"]) + " did not", "all " + str(O["toy_control"]["pages_256x64_max16"]["identical"]) + " answers identical",
]
assert all(L[n]["preempt"] == 0 for n in (280, 288, 290, 291)) and L[292]["preempt"] == 1 and L[293]["preempt"] == 2
assert O["toy_control"]["pages_256x64_max16"]["identical"] == 256
assert O["filler_gauges"]["running_median"] == [128, 129]
assert E2[232]["C_hits"] == 2048 and E2[240]["C_hits"] == 0 and E2[256]["C_hits"] == 0
bad = [w for w in want if w not in t]
print("checks", len(want), "missing", len(bad))
for w in bad:
    print(" -", w)
sys.exit(1 if bad else 0)
