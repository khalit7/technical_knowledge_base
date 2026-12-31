"""Lesson 17, step 2 (CPU): what the judges did with the 200 UltraFeedback pairs shown in both orders.

Reads ~/kb_data/data/l17/inputs/pairs.jsonl and runs/judge_<tag>.jsonl (l17_gpu.py judge <tag>); writes ../data/out/judge.json.
For one call, the judge's pick is the letter with the higher probability of the two (A or B, read from its next token).
  consistent pair: both calls pick the same answer (chosen both times, or rejected both times)
  flipped pair:    the pick follows the position (the same letter both times), so it changes with the order
  agrees:          consistent and picks the dataset's chosen answer
Length: characters of each answer. Run: ~/kb_data/data/l17/venv/bin/python -B l17_judge_sum.py
"""
import json, math, os, pathlib
from math import comb

W = pathlib.Path(os.environ.get("L17_W") or pathlib.Path.home() / "kb_data/data/l17")  # L17_W, L17_OUT: a dry run on dummy runs
OUT = pathlib.Path(os.environ.get("L17_OUT") or pathlib.Path(__file__).resolve().parent.parent / "data/out")
Q = {q["id"]: q for q in map(json.loads, open(W / "inputs/pairs.jsonl"))}


def p_first(c):
    """Probability of 'A' among {A, B} for one call."""
    a = c["lpA"] if c.get("lpA") is not None else -1e9
    b = c["lpB"] if c.get("lpB") is not None else -1e9
    return 1 / (1 + math.exp(b - a))


def binom_two_sided(k, m):
    """Exact two-sided binomial test of k successes in m trials at p = 1/2 (the sign test; on the discordant pairs of a
    paired comparison it is McNemar's exact test)."""
    pk = comb(m, k)
    return min(1.0, sum(comb(m, i) for i in range(m + 1) if comb(m, i) <= pk * (1 + 1e-9)) / 2 ** m)


def summarise(tag, suffix=""):
    calls = {}
    for c in map(json.loads, open(W / f"runs/judge_{tag}{suffix}.jsonl")):
        calls[(c["id"], c["order"])] = c
    skipped = sum("skipped" in c for c in calls.values())
    missing = sum(1 for c in calls.values() if "skipped" not in c and (c["lpA"] is None or c["lpB"] is None))
    # a call with neither letter among the 20 most likely next tokens gave no verdict (expert read v1): it is left
    # out, with its pair, and counted; it is not scored as a 50:50 pick
    no_letter = sum(1 for c in calls.values() if "skipped" not in c and c["lpA"] is None and c["lpB"] is None)
    # a tie (equal scores for "A" and "B": the bfloat16 logits move in steps of 0.25 for the 7B and 0.125 for the
    # 1.5B, so exact ties happen) is no verdict either (expert read v2): left out with its pair and counted
    tie = lambda c: c["lpA"] is not None and c["lpB"] is not None and c["lpA"] == c["lpB"]
    ties = sum(1 for c in calls.values() if "skipped" not in c and tie(c))
    near = {d: sum(1 for c in calls.values() if "skipped" not in c and c["lpA"] is not None and c["lpB"] is not None
                   and abs(c["lpA"] - c["lpB"]) <= d + 1e-9) for d in (0.125, 0.25)}
    res, dropped, dropped_tie = [], 0, 0
    for pid, q in Q.items():
        c1, c2 = calls[(pid, "chosen_first")], calls[(pid, "rejected_first")]
        if "skipped" in c1 or "skipped" in c2:
            continue
        if (c1["lpA"] is None and c1["lpB"] is None) or (c2["lpA"] is None and c2["lpB"] is None):
            dropped += 1
            continue
        if tie(c1) or tie(c2):
            dropped_tie += 1
            continue
        pa1, pa2 = p_first(c1), p_first(c2)
        pick1 = "chosen" if pa1 > 0.5 else "rejected"      # chosen shown as A
        pick2 = "chosen" if pa2 < 0.5 else "rejected"      # chosen shown as B
        p_ch = (pa1 + (1 - pa2)) / 2                       # probability of chosen, averaged over the two orders
        lc, lr = len(q["chosen"]), len(q["rejected"])
        res.append({"id": pid, "pa1": round(pa1, 4), "pa2": round(pa2, 4), "pick1": pick1, "pick2": pick2, "first1": pa1 > 0.5, "first2": pa2 > 0.5,
                    "p_chosen_avg": p_ch, "chosen_longer": lc > lr, "len_c": lc, "len_r": lr,
                    "gap": q["score_chosen"] - q["score_rejected"]})
    n = len(res)
    cons = [r for r in res if r["pick1"] == r["pick2"]]
    flip = [r for r in res if r["pick1"] != r["pick2"]]
    first = sum(r["first1"] for r in res) + sum(r["first2"] for r in res)
    agree = [r for r in cons if r["pick1"] == "chosen"]
    longer_pref = sum((r["pick1"] == "chosen") == r["chosen_longer"] for r in cons)
    by_len = {}
    for name, sel in (("chosen_longer", True), ("chosen_shorter", False)):
        S = [r for r in res if r["chosen_longer"] == sel]
        by_len[name] = {"pairs": len(S), "agree_both_orders": sum(r["pick1"] == r["pick2"] == "chosen" for r in S),
                        "flipped": sum(r["pick1"] != r["pick2"] for r in S),
                        "agree_avg": sum(r["p_chosen_avg"] > 0.5 for r in S)}
    big = [r for r in res if r["gap"] >= 2]
    small = [r for r in res if r["gap"] < 2]
    return {"tag": tag, "pairs": n, "skipped_calls": skipped, "calls_without_both_letters": missing,
            "calls_without_either_letter": no_letter, "pairs_dropped_no_verdict": dropped,
            "tied_calls": ties, "pairs_dropped_tie": dropped_tie, "calls_within": {str(k): v for k, v in near.items()},
            "flip_first_both": sum(1 for r in flip if r["first1"]), "flip_second_both": sum(1 for r in flip if not r["first1"]),
            "flip_sign_test_p": binom_two_sided(sum(1 for r in flip if r["first1"]), len(flip)) if flip else None,
            "len_disc_judge_longer_label_shorter": sum(1 for r in cons if ((r["pick1"] == "chosen") == r["chosen_longer"]) and not r["chosen_longer"]),
            "len_disc_label_longer_judge_shorter": sum(1 for r in cons if r["chosen_longer"] and not ((r["pick1"] == "chosen") == r["chosen_longer"])),
            "label_longer_among_consistent": sum(r["chosen_longer"] for r in cons),
            "consistent": len(cons), "flipped": len(flip), "first_shown_picked": first, "calls": 2 * n,
            "agree_both_orders": len(agree), "disagree_both_orders": len(cons) - len(agree),
            "consistent_prefers_longer": longer_pref, "agree_avg": sum(r["p_chosen_avg"] > 0.5 for r in res),
            "by_length": by_len,
            "by_gap": {"gap_ge_2": {"pairs": len(big), "agree_both": sum(r["pick1"] == r["pick2"] == "chosen" for r in big),
                                    "flipped": sum(r["pick1"] != r["pick2"] for r in big)},
                       "gap_lt_2": {"pairs": len(small), "agree_both": sum(r["pick1"] == r["pick2"] == "chosen" for r in small),
                                    "flipped": sum(r["pick1"] != r["pick2"] for r in small)}},
            "rows": res}


out = {"label_chosen_longer": sum(len(q["chosen"]) > len(q["rejected"]) for q in Q.values()), "pairs": len(Q)}
for tag in ("1.5b", "7b"):
    if (W / f"runs/judge_{tag}.jsonl").exists():
        out[tag] = summarise(tag)
        a, b = out[tag]["len_disc_judge_longer_label_shorter"], out[tag]["len_disc_label_longer_judge_shorter"]
        out[tag]["len_mcnemar_exact_p"] = binom_two_sided(a, a + b) if a + b else None
# the float32 rerun (robustness): verdicts per call compared with the bfloat16 run, call by call
for tag in ("1.5b", "7b"):
    f = W / f"runs/judge_{tag}_fp32.jsonl"
    if f.exists() and tag in out:
        A = {(c["id"], c["order"]): c for c in map(json.loads, open(W / f"runs/judge_{tag}.jsonl"))}
        B = {(c["id"], c["order"]): c for c in map(json.loads, open(f))}
        v = lambda c: "A" if c["lpA"] > c["lpB"] else ("B" if c["lpA"] < c["lpB"] else "tie")
        changed = [k for k in A if v(A[k]) != v(B[k])]
        sf = summarise(tag, "_fp32")
        kept = {r["id"] for r in out[tag]["rows"]}             # like for like: the pairs the bfloat16 run kept
        kf = [r for r in sf["rows"] if r["id"] in kept and r["pick1"] != r["pick2"]]
        out[tag + "_fp32"] = {k: v_ for k, v_ in sf.items() if k != "rows"} | {
            "kept_pairs": len(kept), "kept_flipped": len(kf), "kept_flip_first": sum(1 for r in kf if r["first1"]),
            "calls_changed": len(changed), "changed_from_tie": sum(1 for k in changed if v(A[k]) == "tie"),
            "changed_within_0.25": sum(1 for k in changed if abs(A[k]["lpA"] - A[k]["lpB"]) <= 0.25 + 1e-9)}
# examples shown on the page (full text): the shortest pairs the 7B judge agreed on in both orders, and that it flipped
def full(r, tag):
    q = Q[r["id"]]
    return {"id": r["id"], "judge": tag, "prompt": q["prompt"], "chosen": q["chosen"], "rejected": q["rejected"],
            "score_chosen": q["score_chosen"], "score_rejected": q["score_rejected"], "pick1": r["pick1"], "pick2": r["pick2"],
            "pa1": r["pa1"], "pa2": r["pa2"], "chars": len(q["prompt"]) + len(q["chosen"]) + len(q["rejected"])}
if "7b" in out:
    rs = sorted(out["7b"]["rows"], key=lambda r: len(Q[r["id"]]["prompt"]) + r["len_c"] + r["len_r"])
    out["examples"] = {"agreed": [full(r, "7b") for r in rs if r["pick1"] == r["pick2"] == "chosen"][:6],
                       "flipped": [full(r, "7b") for r in rs if r["pick1"] != r["pick2"]][:6]}
OUT.mkdir(parents=True, exist_ok=True)
json.dump(out, open(OUT / "judge.json", "w"), indent=1)
print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "rows"} if isinstance(v, dict) else v)
                  for k, v in out.items()}, indent=1))
