"""Control check: headline numbers recomputed from out/ (analyse7.py, correct7.py, mtb_guest.py outputs) and looked up in
the built page's text. Run after the build: python3 check_numbers.py (prints every number not found; exit 1 if any)."""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
page = open(os.path.join(HERE, "../../index.html")).read()
text = html.unescape(re.sub(r"<[^>]+>", " ", page)).replace("\u2212", "-")
text = re.sub(r"\s+", " ", text)
A = json.load(open(os.path.join(HERE, "out/lesson7_test.json")))
C = json.load(open(os.path.join(HERE, "out/correct7.json")))
M = json.load(open(os.path.join(HERE, "out/mtb_guest.json")))
f3 = lambda x: f"{x:.3f}"
want = []
g = A["gold"]
want += [f"robin-dpo's story better on {g['x']} pairs (", f"robin-grpo's on {g['y']} (", f"a tie on {g['t']} (",
         f"{A['gold_orders']['same']} of the {A['gold_orders']['pairs']}"]
for k, j in A["judges"].items():
    want.append(f3(j["J"]))
for k in ("sonnet_base", "qwen7b_base", "jury"):
    j = A["judges"][k]
    want += [f"{j['tp']}/{j['m1']}", f"{j['tn']}/{j['m0']}"]
for k in ("qwen7b_check", "sonnet_ref", "qwen7b_ref", "qwen7b_rubric", "qwen7b_built", "qwen7b_noreason", "qwen7b_sample3", "jury", "jury_vs_sonnet"):
    jj = A["levers"][k]["J"]
    want += [(f"{abs(jj['diff']):.3f}" if k == "jury_vs_sonnet" else f"{jj['diff']:+.3f}".lstrip("+")), f"{jj['lo']:+.3f}".lstrip("+") + " to " + f"{jj['hi']:+.3f}"]
ga = C["gold_alone"]
want += [f"{ga['lo']:.2f} to {ga['hi']:.2f}", f"from {ga['lo']:.3f} to {ga['hi']:.3f}"]
for k in ("qwen7b_check", "qwen7b_base"):
    r = C["judges"][k]
    want += [f"{r['corrected']['est']:.3f}"]
m = M["gpt-3.5-turbo"]
want += [f"{100 * m['p']:.1f}%", f"{100 * m['truth']:.1f}%", f"{m['q1']:.3f}", f"{m['q0']:.3f}", f"{m['tp']} wins the judge also calls wins",
         f"{m['cover200']} times"]
m4 = M["gpt-4"]
want += [f"{m4['q1']:.3f}", f"{m4['q0']:.3f}", f"{m4['mean_width_corrected']:.3f}"]
b = C["break_even"]
want += [f"{b['q']:.3f}", f"{b['J']:.3f}", f"{b['se_labels']:.3f}"]
s = C["sonnet"]
want += [f"{s['stale']:.3f}", f"{s['if_800']['lo']:.3f} to {s['if_800']['hi']:.3f}"]
rb = C["rerun_batch"]
want += [f"{rb['ref']['changed']} with the reference, {rb['rubric']['changed']} with the rubric, {rb['check']['changed']} with the checklist",
         f"{rb['ref']['J_first']:.3f} rather than {rb['ref']['J_used']:.3f}", f"{C['rerun']['n'] - C['rerun']['same']} of {C['rerun']['n']}"]
X = json.load(open(os.path.join(HERE, "out/extra7.json")))
cs = X["check_slice_vs_rest"]
want += [f"{cs['slice_yes']} of the {cs['slice_n']} slice pairs against {cs['rest_yes']} of the other {cs['rest_n']}", f"gives {cs['fisher_two_sided']:.3f}"]
cf = X["claude_family"]
want += [f"Claude agrees with Opus's labels on {cf['sens_opus'][0]} of {cf['sens_opus'][1]}, but with the word rule's on only {cf['sens_rule'][0]} of {cf['sens_rule'][1]}",
         f"specificity is {cf['without_flips']['tn']}/{cf['without_flips']['m0']} and its J {cf['without_flips']['J']:.3f}"]
gh = X["gold_half"]
want += [f"0.425 ({gh['lo']:.3f} to {gh['hi']:.3f}, a normal interval", f"{round(100 * gh['sign_test_two_sided'])} times in 100"]
be = X["break_even_closed"]
want += [f"Claude's own rates give {X['se_ratio_claude_own']:.2f} times the labels' standard error", f"is {X['se_ratio_claude_800']:.2f} times the labels'", f"{X['se_ratio_mtb']:.2f} times the labels' standard error", f"{abs(A['levers']['sonnet_base_order1']['J']['diff']):.3f}; {A['levers']['sonnet_base_order1']['J']['lo']:.3f} to +{A['levers']['sonnet_base_order1']['J']['hi']:.3f}"]
want += [f"{X['se_ratio_claude']:.2f} times the labels", f"about {be['J_by_theta']['0.708']:.2f} here"]
want += [f"(J {be['J_by_theta']['0.5']:.3f})", f"at θ = 0.2, {be['J_by_theta']['0.2']:.3f}", f"at θ = 0.1, {be['J_by_theta']['0.1']:.3f}", f"= {be['J']:.3f}, q = {be['q']:.3f}", f"/ 0.531 = {X['mtb_mismatch']['estimate']:.2f}"]
import math
Jc = A["judges"]["sonnet_base"]["J"]; qe = (1 + Jc) / 2; se_q = math.sqrt(qe * (1 - qe) / 80)
want += [f"√({qe:.3f} × {1 - qe:.3f} / 80) = {se_q:.3f}", f"giving {se_q / Jc:.3f}", f"√(0.35 × 0.65 / 80) = {math.sqrt(0.35 * 0.65 / 80):.3f}"]
sv = A["levers"]["sonnet_vs_qwen"]["J"]
want += [f"+{sv['diff']:.3f}, +{sv['lo']:.3f} to +{sv['hi']:.3f}"]
missing = [w for w in want if w not in text]
print(f"check_numbers: {len(want)} numbers, {len(missing)} missing")
for w in missing:
    print("  MISSING", w)
sys.exit(1 if missing else 0)
