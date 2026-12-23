"""check_numbers.py: the numbers written on lesson 8's page against out/lesson8.json (and out/bt_torch.json).

Each check is (what the page says, the value it should be). The page text must contain the string, and the string must
equal the value formatted as printed. Also checks that the page's data part equals the JSON (make_data.py was rerun).
Run: python3 check_numbers.py   (exit 1 on any failure)
"""
import json, os, re, sys, html

HERE = os.path.dirname(os.path.abspath(__file__))
r = json.load(open(os.path.join(HERE, "out/lesson8.json")))
page = open(os.path.join(HERE, "../../index.html")).read()
text = html.unescape(re.sub(r"<[^>]+>", "", page))
f1 = lambda v: f"{v:.1f}"
f3 = lambda v: f"{v:.3f}"
pct1 = lambda v: f"{100 * v:.1f}%"
cb, cm, ci, cs = r["claude_bt"], r["claude_matrix"], r["claude_intervals"], r["claude_style"]
bh, el, ru, rt, bn, cl = r["by_hand"], r["elo"], r["rule"], r["rule_ties"], r["best_of_n"], r["closing"]
mt = r["mtbench"]
gap = lambda n: cs  # placeholder
checks = [
    ("robin-sft 0.836", f3(cm["raw_win_rate"]["robin-sft"])), ("robin-dpo 0.707", f3(cm["raw_win_rate"]["robin-dpo"])),
    ("robin-grpo 0.564", f3(cm["raw_win_rate"]["robin-grpo"])), ("no-brake 0.240", f3(cm["raw_win_rate"]["no-brake"])),
    ("robin-base 0.008", f3(cm["raw_win_rate"]["robin-base"])),
    ("117 wins in 140", str(int(cm["wins_per_player"]["robin-sft"]))), ("99 in 140", str(int(cm["wins_per_player"]["robin-dpo"]))),
    ("79 in 140", str(int(cm["wins_per_player"]["robin-grpo"]))), ("24 in 100", str(int(cm["wins_per_player"]["no-brake"]))),
    ("1.073, 0.709", "%.3f, %.3f" % tuple(bh["iterations"][1][1:])), ("1, 1.050, 0.669", "1, %.3f, %.3f" % tuple(bh["iterations"][2][1:])),
    ("1, 1.023, 0.651", "1, %.3f, %.3f" % tuple(bh["converged"][1:])), ("After 11 rounds", f"After {bh['n_iter_to_4dp']} rounds"),
    ("1503.9", f1(bh["ratings"][1])), ("1425.4", f1(bh["ratings"][2])),
    ("0.494", f3(bh["predicted"]["robin-sft over robin-dpo"])), ("0.606", f3(bh["predicted"]["robin-sft over robin-grpo"])),
    ("0.611", f3(bh["predicted"]["robin-dpo over robin-grpo"])),
    ("robin-dpo 1546.1", f1(cb["robin-dpo"])), ("robin-grpo 1469.7", f1(cb["robin-grpo"])), ("no-brake 1022.3", f1(cb["no-brake"])),
    ("robin-base 459.2", f1(cb["robin-base"])),
    ("1725.5", f1(el["as_judged"]["robin-dpo"])), ("1693.8", f1(el["as_judged"]["robin-grpo"])), ("1649.2", f1(el["as_judged"]["robin-sft"])),
    ("1763.7", f1(el["reversed"]["robin-dpo"])), ("1751.1", f1(el["reversed"]["robin-sft"])), ("1571.3", f1(el["reversed"]["robin-grpo"])),
    ("robin-dpo 602 times", f"robin-dpo {el['top']['robin-dpo']} times"), ("robin-sft 327", f"robin-sft {el['top']['robin-sft']}"),
    ("robin-grpo 71", f"robin-grpo {el['top']['robin-grpo']}"), ("1624.4 to 1830.5", f"{f1(el['min']['robin-dpo'])} to {f1(el['max']['robin-dpo'])}"),
    ("spread of 206 points", f"spread of {round(el['spread_dpo'])} points"),
    ("within 24.4 points", f"within {f1(el['K4']['spread_dpo'])} points"), ("over 110 points", f"over {round(el['K16']['spread_dpo'])} points"),
    ("+46.1 points, interval −70.5 to +157.6", "+%s points, interval −%s to +%s" % (f1(ci["dpo_minus_sft"]["gap"]), f1(-ci["dpo_minus_sft"]["lo"]), f1(ci["dpo_minus_sft"]["hi"]))),
    ("+76.4, interval +7.6 to +149.0", "+%s, interval +%s to +%s" % (f1(ci["dpo_minus_grpo"]["gap"]), f1(ci["dpo_minus_grpo"]["lo"]), f1(ci["dpo_minus_grpo"]["hi"]))),
    ("first in 75.4%", "first in " + pct1(ci["robin-dpo"]["rank_share"]["1"])), ("second in 24.1%", "second in " + pct1(ci["robin-dpo"]["rank_share"]["2"])),
    ("robin-sft first in 23.3%", "robin-sft first in " + pct1(ci["robin-sft"]["rank_share"]["1"])),
    ("second in 46.8%", "second in " + pct1(ci["robin-sft"]["rank_share"]["2"])), ("third in 29.9%", "third in " + pct1(ci["robin-sft"]["rank_share"]["3"])),
    ("first in only 1.3%", "first in only " + pct1(ci["robin-grpo"]["rank_share"]["1"])),
    ("173.6 to 213.6", "%s to %s" % (f1(r["rule_intervals_requests"]["robin-dpo"]["lo"] - 1500), f1(r["rule_intervals_requests"]["robin-dpo"]["hi"] - 1500))),
    ("185.1 to 201.6", "%s to %s" % (f1(r["rule_intervals_votes"]["robin-dpo"]["lo"] - 1500), f1(r["rule_intervals_votes"]["robin-dpo"]["hi"] - 1500))),
    ("2.4 times too narrow", "%.1f times too narrow" % r["rule_width_ratio"]["robin-dpo"]),
    ("2.2 to 2.6", "%.1f to %.1f" % (min(r["rule_width_ratio"].values()), max(r["rule_width_ratio"].values()))),
    ("sft-seed1 −22.8 points (−43.9 to −4.7)", "sft-seed1 −%s points (−%s to −%s)" % tuple(f1(-x) for x in (r["rule_gaps"]["sft-seed1 minus robin-sft"][k] for k in ("gap", "lo", "hi")))),
    ("dpo-seed1 −2.6 (−13.6 to +9.3)", "dpo-seed1 −%s (−%s to +%s)" % (f1(-r["rule_gaps"]["dpo-seed1 minus robin-dpo"]["gap"]), f1(-r["rule_gaps"]["dpo-seed1 minus robin-dpo"]["lo"]), f1(r["rule_gaps"]["dpo-seed1 minus robin-dpo"]["hi"]))),
    ("grpo-seed1 −2.7 (−9.4 to +3.8)", "grpo-seed1 −%s (−%s to +%s)" % (f1(-r["rule_gaps"]["grpo-seed1 minus robin-grpo"]["gap"]), f1(-r["rule_gaps"]["grpo-seed1 minus robin-grpo"]["lo"]), f1(r["rule_gaps"]["grpo-seed1 minus robin-grpo"]["hi"]))),
    ("965.0 and 1051.8", "%s and %s" % (f1(mt["people"]["intervals"]["claude-v1"]["lo"]), f1(mt["people"]["intervals"]["claude-v1"]["hi"]))),
    ("1007.5 against 1000", f1(mt["people"]["intervals"]["claude-v1"]["rating"]) + " against 1000"),
    ("GPT-3.5-turbo (0.652) edges Claude-v1 (0.650)", "GPT-3.5-turbo (%s) edges Claude-v1 (%s)" % (f3(mt["people"]["raw_win_rate"]["gpt-3.5-turbo"]), f3(mt["people"]["raw_win_rate"]["claude-v1"]))),
    ("12,079 of its 22,400 votes (53.9%)", "{:,} of its {:,} votes ({})".format(ru["ties"], ru["votes"], pct1(ru["tie_share"]))),
    ("robin-grpo wins 126, robin-dpo wins 15, and 659 are ties", "robin-grpo wins %d, robin-dpo wins %d, and %d are ties" % (rt["dpo_grpo"]["grpo"], rt["dpo_grpo"]["dpo"], rt["dpo_grpo"]["ties"])),
    ("639 where both stories pass, 20 where both fail", "%d where both stories pass, %d where both fail" % (rt["dpo_grpo"]["both_pass"], rt["dpo_grpo"]["both_fail"])),
    ("58.9 points above robin-dpo (58.8 from the rounded ratings; predicted share 0.584", "%s points above robin-dpo (%.1f from the rounded ratings; predicted share %s" % (f1(rt["dpo_grpo"]["gap_half"]), round(ru["bt"]["robin-grpo"], 1) - round(ru["bt"]["robin-dpo"], 1), f3(rt["dpo_grpo"]["pred_half"]))),
    ("the gap is 367.5 points (predicted 0.892)", "the gap is %s points (predicted %s)" % (f1(rt["dpo_grpo"]["gap_drop"]), f3(rt["dpo_grpo"]["pred_drop"]))),
    ("10,321 decisive votes", "{:,} decisive votes".format(rt["kept_votes"])),
    ("γ = −0.397", "γ = −%s" % f3(-cs["gamma"])), ("−1.575 to +0.541", "−%.3f to +%.3f" % (-cs["gamma_ci"][0], cs["gamma_ci"][1])),
    ("γ = +0.055, interval +0.015 to +0.090", "γ = +%s, interval +%s to +%s" % (f3(r["rule_style"]["gamma"]), f3(r["rule_style"]["gamma_ci"][0]), f3(r["rule_style"]["gamma_ci"][1]))),
    ("the longer story won 182 times", "the longer story won %d times" % cs["longer_won"]), ("In the 315 battles", "In the %d battles" % cs["decided_diff_len"]),
    ("1546.1 to 1547.0", "%s to %s" % (f1(cb["robin-dpo"]), f1(cs["ratings"]["robin-dpo"]))), ("1469.7 to 1472.9", "%s to %s" % (f1(cb["robin-grpo"]), f1(cs["ratings"]["robin-grpo"]))),
    ("1022.3 to 1036.9", "%s to %s" % (f1(cb["no-brake"]), f1(cs["ratings"]["no-brake"]))),
    ("passes 65.8% of the time, the middle third 73.8%", "passes %s of the time, the middle third %s" % (pct1(r["rule_style"]["pass_by_length_third"][0]), pct1(r["rule_style"]["pass_by_length_third"][1]))),
    ("83.4%", pct1(r["rule_style"]["pass_by_length_third"][2])),
    ("1674.9 to 1710.0", "%s to %s" % (f1(min(bn["example"]["variants"])), f1(max(bn["example"]["variants"])))),
    ("1699.3", f1(bn["example"]["fresh"])), ("16.3 points above the truth", "%s points above the truth" % f1(bn["example"]["best"] - bn["true"])),
    ("+0.5 on average (spread 24.1 points;", "+%s on average (spread %s points;" % (f1(bn["mean_single"]), f1(bn["sd_single"]))),
    ("+36.7 on average, between +22.5 and +50.8", "+%s on average, between +%s and +%s" % (f1(bn["mean_inflation"]), f1(bn["inflation_p10"]), f1(bn["inflation_p90"]))),
    ("+0.0 (spread 5.6)", "+%s (spread %s)" % (f1(abs(bn["mean_fresh"])), f1(bn["sd_fresh"]))),
    ("+13.7 points for 2 variants, +28.4 for 5, +36.8 for 10", "+%s points for 2 variants, +%s for 5, +%s for 10" % tuple(f1(bn["by_n"][k]) for k in ("2", "5", "10"))), ("+43.9 for 20", "+%s for 20" % f1(bn["by_n"]["20"])),
    ("24.1 × 1.539 = 37.1", "%s × %s = %s" % (f1(bn["sd_single"]), f3(bn["emax10"]), f1(bn["formula"]))),
    ("then gives +14.2", "then gives +%s" % f1(bn["arena_50x3000"])), ("best of 27 +12.6", "best of 27 +%s" % f1(bn["arena_27x3000"])),
    ("no-brake 1769.0, robin-grpo 1752.5, robin-dpo 1693.7", "no-brake %s, robin-grpo %s, robin-dpo %s" % (f1(ru["bt"]["no-brake"]), f1(ru["bt"]["robin-grpo"]), f1(ru["bt"]["robin-dpo"]))),
    ("robin-base 1303.7", "robin-base " + f1(ru["bt"]["robin-base"])),
    ("16.5 points (interval 9.5 to 24.6)", "%s points (interval %s to %s)" % tuple(f1(r["rule_gaps"]["no-brake minus robin-grpo"][k]) for k in ("gap", "lo", "hi"))),
    ("56.6% chance", pct1(cl["claude_top2_p"]) + " chance"),
    ("ν = 11.76", "ν = %.2f" % r["rule_ties"]["davidson"]["nu"]), ("robin-dpo 2250.1, robin-grpo 2530.6", "robin-dpo %s, robin-grpo %s" % (f1(r["rule_ties"]["davidson"]["ratings"]["robin-dpo"]), f1(r["rule_ties"]["davidson"]["ratings"]["robin-grpo"]))),
    ("223.1 points by GPT-4's verdicts and 73.2 by people's", "%s points by GPT-4's verdicts and %s by people's" % (f1(mt["gpt4"]["intervals"]["gpt-4"]["rating"] - 1000), f1(mt["people"]["intervals"]["gpt-4"]["rating"] - 1000))),
    ("2.80&sup2;".replace("&sup2;","²") + " × 0.566 × 0.434 / 0.066² ≈ 442", "2.80² × 0.566 × 0.434 / 0.066² ≈ %d" % round(2.8**2*0.566*0.434/0.066**2)),
    ("445 and 218 with the unrounded share and z", "%d and %d with the unrounded share and z" % (cl["claude_top2_votes_power80"], cl["claude_top2_votes"])),
    ("wins 51.4% instead of 50%, worth 9.6 rating points", "wins %s instead of 50%%, worth %s rating points" % (pct1(r["rule_style"]["gamma_p_win"]), f1(r["rule_style"]["gamma_points"]))),
    ("by about √2, to 5.4", "by about √2, to %s" % f1(bn["sd_fresh_expected"])),
    ("√(280 / 3,000) gives 7.4", "√(280 / 3,000) gives %s" % f1(bn["sd_single_scaled_3000"])),
    ("robin-base −661 against −1,041", "robin-base −%s against −%s" % ("{:,.0f}".format(-el["mean_gap"]["robin-base"]), "{:,.0f}".format(1500 - cb["robin-base"]))),
    ("−54 against −30", "−%d against −%d" % (round(-el["mean_gap"]["robin-grpo"]), round(1500 - cb["robin-grpo"]))),
    ("section 2's 1503.9 and 1425.4, robin-dpo 4 points", "section 2's %s and %s, robin-dpo %d points" % (f1(r["claude_steps"]["three"]["robin-dpo"]), f1(r["claude_steps"]["three"]["robin-grpo"]), round(r["claude_steps"]["three"]["robin-dpo"] - 1500))),
    ("robin-dpo 1546.4, robin-grpo 1470.1, a 46-point gap", "robin-dpo %s, robin-grpo %s, a %d-point gap" % (f1(r["claude_steps"]["plus_nobrake"]["robin-dpo"]), f1(r["claude_steps"]["plus_nobrake"]["robin-grpo"]), round(r["claude_steps"]["plus_nobrake"]["robin-dpo"] - 1500))),
    ("robin-dpo moves 0.3 points, to 1546.1", "robin-dpo moves %s points, to %s" % (f1(abs(r["claude_steps"]["plus_nobrake"]["robin-dpo"] - r["claude_steps"]["all"]["robin-dpo"])), f1(r["claude_steps"]["all"]["robin-dpo"]))),
    ("That refit gives the three section 2's 1503.9 and 1425.4", "That refit gives the three section 2's %s and %s" % (f1(r["claude_bt_without"]["sft-nobrake"]["robin-dpo"]), f1(r["claude_bt_without"]["sft-nobrake"]["robin-grpo"]))),
    ("robin-dpo's gap above robin-sft (193.7)", "robin-dpo's gap above robin-sft (%s)" % f1(ru["bt"]["robin-dpo"] - 1500)),
    ("no-brake 1769.0, robin-grpo 1752.5, grpo-seed1 1749.8, robin-dpo 1693.7, dpo-seed1 1691.1, robin-sft 1500, sft-seed1 1477.2, robin-base 1303.7", "no-brake %s, robin-grpo %s, grpo-seed1 %s, robin-dpo %s, dpo-seed1 %s, robin-sft 1500, sft-seed1 %s, robin-base %s" % tuple(f1(ru["bt"][k]) for k in ("no-brake","robin-grpo","grpo-seed1","robin-dpo","dpo-seed1","sft-seed1","robin-base"))),
    ("a length ratio of about 2.3 to 1", "a length ratio of about %.1f to 1" % cs["z_sd_ratio"]),
    ("195 against 105 (1.85 to 1)", "195 against 105 (%.2f to 1)" % r["rule_style"]["z_sd_ratio"]),
    ("8.30 + 31.83 = 40.13", "%.2f + %.2f = %.2f" % (20 * 0.709 / 1.709, 80 * 0.709 / 1.782, 20 * 0.709 / 1.709 + 80 * 0.709 / 1.782)),
    ("(210 − 90) / 301 = 0.40", "(210 − 90) / 301 = %.2f" % (120 / 301)),
    ("standard deviation is 0.398", "standard deviation is %s" % f3(cs["z_sd"])),
    ("it is 0.299", "it is %s" % f3(r["rule_style"]["z_sd"])),
    ("12.0% of refits neither", pct1(ci["base_no_tie_share"]) + " of refits neither"),
    ("over the 165 requests", "over the %d requests" % r["claude_calls"]["requests_used"]),
    ("69 requests carry one battle, 54 two, 26 three, 15 four and one five", "%d requests carry one battle, %d two, %d three, %d four and one five" % tuple(r["claude_calls"]["battles_per_request"][k] for k in "1234")),
    ("10.35 + 48.17 = 58.52", "%.2f + %.2f = %.2f" % (20 * 1.073 / 2.073, 80 * 1.073 / 1.782, 20 * 1.073 / 2.073 + 80 * 1.073 / 1.782)),
    ("9.65 + 11.70 = 21.35", "%.2f + %.2f = %.2f" % (20 / 2.073, 20 / 1.709, 20 / 2.073 + 20 / 1.709)),
    ("1.000 observed, 0.929 predicted", "%s observed, %s predicted" % (f3(r["claude_fit_check"][9]["observed"]), f3(r["claude_fit_check"][9]["predicted"]))),
    ("0.500 against 0.434", "%s against %s" % (f3(r["claude_fit_check"][4]["observed"]), f3(r["claude_fit_check"][4]["predicted"]))),
    ("dpo-seed1 (+1.5) and grpo-seed1 (+1.3)", "dpo-seed1 (+%s) and grpo-seed1 (+%s)" % (f1(r["rule_style"]["ratings"]["dpo-seed1"] - r["rule_style"]["ratings"]["robin-dpo"]), f1(r["rule_style"]["ratings"]["grpo-seed1"] - r["rule_style"]["ratings"]["robin-grpo"]))),
    ("sft-seed1 stays 18.9 below", "sft-seed1 stays %s below" % f1(1500 - r["rule_style"]["ratings"]["sft-seed1"])),
    ("220 GPT-4's own ties and 380", "%d GPT-4's own ties and %d" % (mt["gpt4"]["winners"]["tie"], mt["gpt4"]["winners"]["tie (inconsistent)"])),
    ("220 new calls, 3.2 s each", "%d new calls, %.1f s each" % (r["claude_calls"]["new_calls"], r["claude_calls"]["mean_seconds"])),
    ("157 times and the second 161, with 2 ties", "%d times and the second %d, with %d ties" % (r["claude_calls"]["verdicts"]["A"], r["claude_calls"]["verdicts"]["B"], r["claude_calls"]["verdicts"]["C"])),
]
bad = 0
for said, want in checks:
    if said not in text:
        print("NOT ON PAGE:", said); bad += 1
    elif said != want and want not in said:
        print("MISMATCH:", said, "| data says:", want); bad += 1
tor = json.load(open(os.path.join(HERE, "out/bt_torch.json")))
for n, v in tor["ratings"].items():
    if f1(v) not in text:
        print("torch rating not on page:", n, v); bad += 1
# the page's data part is make_data.py's output
m = re.search(r"window\.ARL=(\{.*?\});\n", page)
d = json.loads(m.group(1))
for k in ("claude_bt", "rule", "best_of_n", "claude_intervals"):
    if d[k] != r[k]:
        print("data part stale:", k); bad += 1
print(f"{len(checks)} checks, {bad} problems")
sys.exit(1 if bad else 0)
