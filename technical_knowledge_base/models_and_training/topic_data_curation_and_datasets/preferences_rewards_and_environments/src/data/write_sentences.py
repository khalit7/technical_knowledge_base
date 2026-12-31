"""Writes out/sentences.json: the Reading sentences whose wording depends on the direction of a result, written by hand
AFTER reading the runs (2026-12-31); every number in them is formatted here from out/check.json and out/judge.json,
so a rerun that changes a number changes it here too (the wording must then be reread). Run after l17_check.py and
l17_judge_sum.py, before build.sh."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from make_page_js import nci, ci, pct, n, OUT  # noqa: E402  (make_page_js writes its outputs on import; harmless)
def sci(x):
    m, e = f"{x:.0e}".split("e")
    return f"{m} &times; 10<sup>&minus;{int(e[1:])}</sup>"


C = json.load(open(OUT / "check.json")); J = json.load(open(OUT / "judge.json"))
j7, j1 = J["7b"], J["1.5b"]
pa = C["pat_all"]; e0m1 = pa.get("010", 0) + pa.get("011", 0)
mi, mn = C["norm_math_int"], C["norm_math_nonint"]
f7, f1 = J.get("7b_fp32"), J.get("1.5b_fp32")
g = j7["by_gap"]
S = {
 "open_sentence": (f'a checker comparing strings scored 0 on {n(e0m1)} of a small model\'s maths answers that a checker comparing mathematical values accepted (neither is the truth; section 4), '
                   f'and a 7-billion-weight judge, shown each pair of answers twice in swapped order, picked the same position both times on {n(j7["flipped"])} of {n(j7["pairs"])} pairs (section 3).'),
 "judge_sentence": (f'The flips are not random: in {n(j7["flip_first_both"])} of the 7B judge\'s {n(j7["flipped"])} flipped pairs it picked the answer shown first both times. '
                    f'They gather where GPT-4\'s two overall scores are close (under 2 apart): such pairs are {n(g["gap_lt_2"]["pairs"])} of the {n(j7["pairs"])}, but hold {n(g["gap_lt_2"]["flipped"])} of the {n(j7["flipped"])} flips.'),
 "judge_full": (f'Intervals. Each 95% interval (Wilson\'s method) is the range of true rates that could well give a count like ours, reading our pairs as a random sample of the 1,728 the test split holds (ties aside: the pairs left out for a tie are not random). '
                f'7B judge: agreed on {nci(j7["agree_both_orders"], j7["pairs"])}, flipped on {nci(j7["flipped"], j7["pairs"])}. '
                f'1.5B judge: agreed on {nci(j1["agree_both_orders"], j1["pairs"])}, disagreed on {n(j1["disagree_both_orders"])}, flipped on {nci(j1["flipped"], j1["pairs"])}.</p>'
                f'<p>First position. Both judges pick the answer shown first in most calls on their kept pairs ({pct(j7["first_shown_picked"], j7["calls"])} of the 7B\'s {n(j7["calls"])}, {pct(j1["first_shown_picked"], j1["calls"])} of the 1.5B\'s {n(j1["calls"])}). '
                f'Of the flipped pairs, the 7B went to the first answer in {n(j7["flip_first_both"])} against {n(j7["flip_second_both"])} to the second, the 1.5B in {n(j1["flip_first_both"])} against {n(j1["flip_second_both"])}. '
                f'The exact sign test asks how often a split this lopsided would happen if each flip were a coin toss between first and second: p = {sci(j7["flip_sign_test_p"])} for the 7B, {sci(j1["flip_sign_test_p"])} for the 1.5B.</p>'
                f'<p>Score gap. Where the 7B gives one verdict, it agrees with the label on {nci(j7["agree_both_orders"], j7["consistent"])} pairs. '
                f'It agrees in both orders on {n(g["gap_ge_2"]["agree_both"])} of the {n(g["gap_ge_2"]["pairs"])} pairs whose GPT-4 overall scores are 2 or more apart and {n(g["gap_lt_2"]["agree_both"])} of the {n(g["gap_lt_2"]["pairs"])} closer ones, '
                f'and flips {n(g["gap_lt_2"]["flipped"])} of the close pairs against {n(g["gap_ge_2"]["flipped"])} of the others.'),
 "length_sentence": (f'On the pairs where the judge and the label part, the judge took the longer answer against the label in {n(j7["len_disc_judge_longer_label_shorter"])} and the label the longer against the judge in {n(j7["len_disc_label_longer_judge_shorter"])}; '
                     f'McNemar\'s exact test asks how often a split this lopsided would happen if each such pair were a coin toss: p = {j7["len_mcnemar_exact_p"]:.3f}.'),
 "norm_sentence": (f'math-verify read each of the {n(mn["disagree_em"])} as the label\'s value written another way (x^4 - 16 for the label x^4-16, 70 for 70^\\circ, -\\frac{{100}}{{9}} for \\frac{{-100}}{{9}}) and exact string rejected it. '
                   f'This run did not check whether math-verify accepts wrong answers, so neither checker is the truth here.'),
 "res_link": f'{n(e0m1)} of them are the opening\'s answers that math-verify accepted and exact string rejected' + ('; none went the other way.' if not sum(v for k, v in pa.items() if k[:2] == "10") else f'; {n(sum(v for k, v in pa.items() if k[:2] == "10"))} went the other way.'),
 "fp32_sentence": ((f'A rerun changed all of that at once: Hugging Face transformers instead of vLLM, another attention kernel, one call at a time instead of batches, and float32 for the final scores '
                    f'(the whole 1.5B model in float32; the 7B with its weights still in bfloat16 and only its last layer in float32; A8). '
                    f'{n(f7["calls_changed"])} of the 7B judge\'s 400 verdicts changed (all {n(f7["changed_from_tie"])} were ties) and {n(f1["calls_changed"])} of the 1.5B\'s ({n(f1["changed_from_tie"])} ties, the rest one or two steps from a tie). '
                    f'On the same kept pairs, the 7B then flipped {n(f7["kept_flipped"])} of {n(f7["kept_pairs"])} ({n(f7["kept_flip_first"])} to the first answer against {n(f7["kept_flipped"] - f7["kept_flip_first"])}), as before, '
                    f'and the 1.5B {n(f1["kept_flipped"])} of {n(f1["kept_pairs"])}, against {n(j1["flipped"])}; with the tied pairs back in, {n(f7["flipped"])} of {n(f7["pairs"])} and {n(f1["flipped"])} of {n(f1["pairs"])}. '
                    f'So the verdicts are robust to all four changes together; the rerun cannot say which of them, if any, causes a flip.') if f7 and f1 else "PENDING"),
 "moved_sentence": 'A difficulty filter counting with exact string would drop them as never solved, although by math-verify\'s reading the student solves them.',
 "sum_norm": f'on MATH, exact string and math-verify parted on {n(mi["disagree_em"])} of {n(mi["accepted_em"])} accepted answers with integer labels and {n(mn["disagree_em"])} of {n(mn["accepted_em"])} with other labels: normalise labels to a form one rule reads.',
}
json.dump(S, open(OUT / "sentences.json", "w"), indent=1, ensure_ascii=False)
for k, v in S.items(): print(k, ":", v)
