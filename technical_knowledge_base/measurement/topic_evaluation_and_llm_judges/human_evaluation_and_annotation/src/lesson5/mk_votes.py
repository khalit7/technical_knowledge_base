"""mk_votes.py: the published MT-Bench human votes as a small extract for lesson 5 (no conversation text).

Input: lmsys/mt_bench_human_judgments, split "human" (CC BY 4.0), downloaded 2026-12-23 to
~/kb_data/evaluation/l5/raw/mtb_human.parquet (override with EVAL_L5). 3,355 votes by 'expert_*' (graduate students)
and 'author_*' (the paper's authors) on pairs of answers from six models to MT-Bench's 80 questions, two turns.
Output: votes.json, one row per vote: [turn, question_id, model_a, model_b, winner, judge], with the two models put
in alphabetical order (winner swapped with them), so that "A" always names the same model of a pair.
Run: uv run --with pandas --with pyarrow python3 mk_votes.py
"""
import json, os
import pandas as pd

RAW = os.environ.get("EVAL_L5", os.path.expanduser("~/kb_data/evaluation/l5")) + "/raw/mtb_human.parquet"
H = pd.read_parquet(RAW)
rows = []
for r in H.itertuples():
    a, b, w = r.model_a, r.model_b, r.winner
    if a > b:
        a, b = b, a
        w = {"model_a": "model_b", "model_b": "model_a"}.get(w, w)
    rows.append([int(r.turn), int(r.question_id), a, b, {"model_a": "A", "model_b": "B", "tie": "T"}[w], r.judge])
rows.sort()
json.dump({"source": "https://huggingface.co/datasets/lmsys/mt_bench_human_judgments (split human, CC BY 4.0), read 2026-12-23",
           "votes": rows}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "votes.json"), "w"), separators=(",", ":"))
print(len(rows))

# Round 2 (2026-12-23): GPT-4's pairwise verdicts on the same comparisons (split "gpt4_pair", downloaded to
# raw/mtb_gpt4_pair.parquet), for scoring GPT-4 exactly as the experts are scored. "tie (inconsistent)" (GPT-4 changed
# its verdict when the answers were swapped) counts as a tie, as in the paper's setup S1. Output: gpt4_votes.json.
G4 = os.environ.get("EVAL_L5", os.path.expanduser("~/kb_data/evaluation/l5")) + "/raw/mtb_gpt4_pair.parquet"
if os.path.exists(G4):
    G = pd.read_parquet(G4); g = []
    for r in G.itertuples():
        a, b, w = r.model_a, r.model_b, r.winner
        if a > b:
            a, b = b, a
            w = {"model_a": "model_b", "model_b": "model_a"}.get(w, w)
        g.append([int(r.turn), int(r.question_id), a, b, {"model_a": "A", "model_b": "B"}.get(w, "T")])
    g.sort()
    json.dump({"source": "https://huggingface.co/datasets/lmsys/mt_bench_human_judgments (split gpt4_pair, CC BY 4.0), read 2026-12-23; inconsistent counted as tie",
               "votes": g}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gpt4_votes.json"), "w"), separators=(",", ":"))
    print(len(g))
