"""make_data.py: writes ../parts/40_js_l7_data.js (window.L7), the data of lesson 7's Reading figures, from
out/lesson7_test.json (analyse7.py test), out/correct7.json (correct7.py), out/mtb_guest.json (mtb_guest.py), the
verdict caches and $EVAL_L7/items.json. Also writes out/examples.json: every text the page quotes (stories, replies),
so the quotes are checkable without the files outside the repo.
Run: python3 analyse7.py test && python3 correct7.py && python3 mtb_guest.py && python3 make_data.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jobs7 as J  # noqa: E402
from analyse7 import load_claude, load_qwen, gold_of, judge_both, maj  # noqa: E402

R = J.load()
C, T = load_claude()
Q7, Q15 = load_qwen("7b"), load_qwen("1.5b")
A = json.load(open(os.path.join(HERE, "out/lesson7_test.json")))
CO = json.load(open(os.path.join(HERE, "out/correct7.json")))
MG = json.load(open(os.path.join(HERE, "out/mtb_guest.json")))
test = J.slice_keys("test")
G, how = gold_of(R, test, C)
d = C[("opus", "gold")]
SB = judge_both(C[("sonnet", "base")], test)
QB = judge_both({k: v[0] for k, v in Q7["base"].items()}, test)
Q1 = judge_both({k: v[0] for k, v in Q15["base"].items()}, test)
tiles = []
for p, i in test:
    o = [d.get((p, i, 0), ""), d.get((p, i, 1), "")]
    tiles.append([p, G[(p, i)], "w" if how[(p, i)] == "rule" else "o", o[0], o[1], SB[(p, i)], QB[(p, i)], Q1[(p, i)]])


def jr(name):
    r = A["judges"][name]
    return {k: r[k] for k in ("tp", "fn", "fp", "tn", "m1", "m0", "sens", "spec", "acc", "J", "judge_rate")}


def lv(name):
    r = A["levers"][name]["J"]
    return [r["a"], r["b"], r["diff"], r["lo"], r["hi"]]


judges = {k: jr(k) for k in ("sonnet_base", "sonnet_ref", "sonnet_base_order0", "qwen7b_base", "qwen7b_ref", "qwen7b_rubric",
                             "qwen7b_check", "qwen7b_built", "qwen7b_noreason", "qwen7b_sample3", "qwen7b_base_order0",
                             "qwen7b_base_order1", "qwen1.5b_base", "jury")}
levers = {k: lv(k) for k in ("sonnet_ref", "sonnet_base_order0", "qwen7b_ref", "qwen7b_rubric", "qwen7b_check", "qwen7b_built",
                             "qwen7b_noreason", "qwen7b_sample3", "qwen7b_base_order0", "qwen7b_base_order1", "jury", "jury_vs_sonnet")}
ex = {
    "p37": {"words": R[37]["words"], "dpo": R[37]["pairs"][0]["dpo"], "grpo": R[37]["pairs"][0]["grpo"],
            "dpo_used": R[37]["pairs"][0]["dpo_used"], "sonnet_base_order0": T[("sonnet", "base", 37, 0, 0)],
            "sonnet_ref_order0": T[("sonnet", "ref", 37, 0, 0)]},
    "p35_gold": [T[("opus", "gold", 35, 0, 0)], T[("opus", "gold", 35, 0, 1)]],
    "rubric": J.RUBRIC, "check": J.CHECK_Q,
}
json.dump(ex, open(os.path.join(HERE, "out/examples.json"), "w"), indent=1)
m = MG["gpt-3.5-turbo"]
D = {
    "tiles": tiles, "judges": judges, "levers": levers,
    "gold": {"y": A["gold"]["y"], "x": A["gold"]["x"], "t": A["gold"]["t"], "rule": A["gold_by_how"]["rule"],
             "orders": A["gold_orders"], "alone": CO["gold_alone"]},
    "mtb": {k: m[k] for k in ("n", "m", "tp", "fn", "fp", "tn", "q1", "q0", "p", "truth", "corrected", "labels_alone", "cover200")},
    "mtb_gpt4": {k: MG["gpt-4"][k] for k in ("q1", "q0", "p", "truth", "corrected")},
    "robin_corr": {k: CO["judges"][k] for k in ("qwen7b_base", "qwen7b_check")},
    "sonnet_corr": {k: CO["sonnet"][k] for k in ("own", "stale", "fresh", "truth", "if_800")},
    "break_even": CO["break_even"],
    "rerun": CO["rerun"],
    "rerun_band": max(abs(r["J_first"] - r["J_used"]) for r in CO["rerun_batch"].values()),
    "p37": {k: ex["p37"][k] for k in ("words", "dpo_used")},
}
out = "// written by src/lesson7/make_data.py from out/*.json and the judges' verdicts; do not edit by hand\nwindow.L7=" + \
      json.dumps(D, separators=(",", ":")) + ";\n"
open(os.path.join(HERE, "../parts/40_js_l7_data.js"), "w").write(out)
print(len(out), "bytes")
