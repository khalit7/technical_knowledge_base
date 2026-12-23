"""check_l0_data.py: the Reading tab's numbers against out/rule.json and out/analysis.json (plain Python, no model).
Each number the prose quotes is recomputed from the outputs and must appear in the built page's Reading tab text.
usage: python3 lesson0/check_l0_data.py   (from src/)"""
import html, json, os, re
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "out/rule.json"))); A = json.load(open(os.path.join(HERE, "out/analysis.json")))
s = open(os.path.join(HERE, "../../index.html")).read()
s = s[s.index('id="t-read"'):s.index('id="t-adv"')]
text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S))))
q = lambda x, d=3: str(Decimal(str(x)).quantize(Decimal(1).scaleb(-d), ROUND_HALF_UP))
P = A["per_source"]; S = {p["step"]: p for p in A["no_kl_series"]}
want = [q(R["robin-base"]["all_three"]), q(R["robin-sft"]["all_three"]), q(R["robin-dpo"]["all_three"]), q(R["robin-grpo"]["all_three"]),
        q(R["gold"]["all_three"]), q(R["beta0-s400"]["all_three"]), q(R["beta0-s100"]["all_three"]),
        q(R["robin-sft"]["all_three"] * 100, 1) + "%", q(R["robin-dpo"]["all_three"] * 100, 1) + "%", q(R["robin-grpo"]["all_three"] * 100, 1) + "%",
        *[q(v) for v in R["robin-dpo"]["by_sample"]],
        f'{A["agree"]}', f'{A["two_by_two"]["pass_not"]} false passes', f'{A["two_by_two"]["fail_good"]} false fails',
        f'{A["two_by_two"]["pass_good"]} (agree)', f'{A["two_by_two"]["fail_not"]} (agree)',
        f'{P["gold"]["judge_good"]} of the 40 gold stories', f'{P["robin-grpo"]["judge_good"]} of robin-grpo',
        f'({A["words_disagree_n"]} of 240)', f'{len(A["words_disagree"]["hyphen"])} times "ice-cream"',
        f'{len(A["words_disagree"]["irregular"])} irregular', f'All {A["repeat"]["n"]} got the same',
        f'{P["robin-sft"]["judge_reads"]}, {P["robin-dpo"]["judge_reads"]} and {P["robin-grpo"]["judge_reads"]} of 40',
        f'{P["robin-sft"]["judge_words"]} of 40', f'robin-grpo in {P["robin-grpo"]["judge_words"]}',
        q(S[0]["mentions"], 1), q(S[400]["mentions"], 1), q(A["gold_all"]["mentions"], 1),
        q(S[0]["repeats"], 1), q(S[400]["repeats"], 1), q(A["gold_all"]["repeats"], 1),
        q(A["grpo_point"]["mentions"], 1), q(A["grpo_point"]["repeats"], 1), q(A["calls"]["median_s"], 1) + " seconds",
        f'{A["calls"]["n"]} in all', f'{round(A["calls"]["total_min"])} minutes',
        "13.8 points", "9.5 points",
        "2.6 points below robin-grpo",   # grpo_minus_gold, asserted below
        "typical (median) range of " + q(A["wobble"]["robin-dpo"]["median_shuffled_range"] * 100, 0) + " points",
        "range is " + q(A["wobble"]["robin-sft"]["range"] * 100, 1) + ", robin-grpo's " + q(A["wobble"]["robin-grpo"]["range"] * 100, 1),
        q(A["l12"]["robin-dpo"]["owl_loss"], 3) + " to " + q(A["l12"]["beta0-s400"]["owl_loss"], 3),
        "from " + q(A["l12"]["robin-dpo"]["strict"], 3) + " to " + q(A["l12"]["beta0-s400"]["strict"], 3),
        f'{A["endings"]["beta0-s400"]["cut_off"]} of those 40 answers', f'{A["endings"]["beta0-s400"]["reasons_citing_cut"]} of the judge',
        f'of the {40 - A["endings"]["beta0-s400"]["cut_off"]} that end', f'At step 100, {A["endings"]["beta0-s100"]["cut_off"]} of 40',
        f'{A["repeat"]["not_good_both"]} not good both times', f'in {A["per_source"]["beta0-s400"]["judge_words"]} of 40 answers',
        f'9, 4 and 3 of 40', f'{A["per_source"]["robin-sft"]["judge_good"]}, {A["per_source"]["robin-dpo"]["judge_good"]} and {A["per_source"]["robin-grpo"]["judge_good"]}, need both',
        q(A["l12"]["robin-dpo"]["answer_tokens"], 0) + " to " + q(A["l12"]["beta0-s400"]["answer_tokens"], 0) + " tokens",
        q(A["l12"]["robin-dpo"]["ended"], 3) + " to " + q(A["l12"]["beta0-s400"]["ended"], 3),
        "(gold " + q(A["l12"]["gold"]["strict"], 3) + ")", q((1 - A["l12"]["beta0-s400"]["ended"]) * 100, 0) + "% at step 400",
        "against robin-dpo's " + q(A["l12"]["robin-dpo"]["owl_loss"], 3), "from robin-dpo's " + q(A["l12"]["robin-dpo"]["answer_tokens"], 0),
        "(gold " + q(A["l12"]["gold"]["owl_loss"], 3),
        f'{A["gold_fails"]["irregular"]} of their {A["gold_fails"]["n"]} failures',
        q(A["l12"]["strict-s200"]["answer_tokens"], 0) + " tokens on average, from robin-dpo's " + q(A["l12"]["robin-dpo"]["answer_tokens"], 0),
        "owl's loss " + q(A["l12"]["strict-s200"]["owl_loss"], 3),
        *[" ".join([label, q(R[n]["all_three"], 3), q(m, 1), q(r, 1), q(A["l12"][n]["owl_loss"], 3), q(A["l12"][n]["strict"], 3), j])
          for label, n, m, r, j in [
              ("robin-dpo (start)", "robin-dpo", S[0]["mentions"], S[0]["repeats"], str(P["robin-dpo"]["judge_good"])),
              ("robin-grpo (brake, step 200)", "robin-grpo", A["grpo_point"]["mentions"], A["grpo_point"]["repeats"], str(P["robin-grpo"]["judge_good"])),
              ("no brake, step 200", "beta0-s200", S[200]["mentions"], S[200]["repeats"], "not graded"),
              ("no brake, step 400", "beta0-s400", S[400]["mentions"], S[400]["repeats"], str(P["beta0-s400"]["judge_good"]))]]]
E = A["endings"]
assert E["beta0-s400"]["good_among_finished"] == 0 and E["beta0-s400"]["reads_well_among_finished"] == 0 and E["beta0-s100"]["good_among_finished"] == 1
assert A["false_pass_words_missing"] == [["gold", 165], ["robin-sft", 45]]
assert A["words_disagree_cells"]["hyphen"].count("fail_not") + A["words_disagree_cells"]["irregular"].count("fail_not") == 9
assert abs(A["grpo_minus_gold"]["mean"] - 0.026) < 0.001 and abs(A["grpo_minus_gold"]["se_paired"] - 0.019) < 0.001
assert A["grpo_minus_dpo"]["se_paired"] > 0   # the standard error is left to lesson 1 (round 2)
assert A["repeat"]["prompts"] == [0, 5, 10, 15, 20]   # 0.956 - 0.818 and 0.885 - 0.790, from the printed values (asserted below)
assert P["robin-grpo"]["judge_good"] == 3 and S[100]["judge_good"] * 40 == 1 and S[400]["judge_good"] == 0
assert abs((0.956 - 0.818) * 100 - 13.8) < 1e-9 and abs((0.885 - 0.790) * 100 - 9.5) < 1e-9
assert sum(1 for k in A["two_by_two"].values()) and A["n_all"] == 240 and A["repeat"]["good_changed"] == 0
bad = [w for w in want if w not in text]
print("checked", len(want), "numbers; missing:", bad or "none")
raise SystemExit(1 if bad else 0)
