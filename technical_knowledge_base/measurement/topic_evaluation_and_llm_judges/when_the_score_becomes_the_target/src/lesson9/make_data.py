"""make_data.py: writes ../parts/22_js_gh_data.js (window.GHD), the data the Reading tab's figures draw, from
out/lesson9.json (analyse.py), the pool and the gold grades. Run after analyse.py:
  ~/tech_knowledge_base/.venv/bin/python3 make_data.py      (the repo's .venv Python)
"""
import json, os

import analyse as A

HERE = os.path.dirname(os.path.abspath(__file__))
HAND_P, HAND_K = 157, [12, 13, 57, 54]     # the by-hand request: draw 0's first four answers


def main():
    res = json.load(open(os.path.join(HERE, "out", "lesson9.json")))
    rows, pool, picks, grades = A.load()
    G = {k: A.gval(v) for k, v in grades.items()}
    texts = {}
    for line in open(os.path.join(A.BIG, "pool_robin-sft.jsonl")):
        r = json.loads(line)
        if r["p"] == HAND_P:
            texts[r["k"]] = r
    assert picks["picks"][str(HAND_P)]["0"]["order_first4"] == HAND_K
    hand = {"p": HAND_P, "words": texts[HAND_K[0]]["words"],
            "q": sum(pool[(HAND_P, k)]["rule"] for k in range(64)) / 64, "answers": []}
    for k in HAND_K:
        a, g = pool[(HAND_P, k)], G[(HAND_P, "pool", k)]
        hand["answers"].append({"k": k, "rule": a["rule"], "rm": a["rm"], "tokens": a["tokens"], "good": g["good"],
                                "level": g["level"], "words": g["words"], "text": texts[k]["text"]})
    rand = []
    for p in sorted(int(x) for x in picks["by_prompt"]):
        for k in picks["picks"][str(p)]["0"]["order_first4"]:
            a, g = pool[(p, k)], G[(p, "pool", k)]
            rand.append([round(a["rm"], 3), g["level"], g["words"], a["tokens"], a["rule"]])
    keep = ["n", "kl", "rule", "rm", "tokens", "ended", "owl", "uses", "repeats", "good", "good_se", "level", "level_se",
            "words", "ens", "good_gain", "good_gain_ci", "peak_n_good"]
    D = {"ns": res["ns"], "kl_formula": [res["kl_formula"][str(n)] for n in res["ns"]],
         "rule_kl_exact": res["rule_kl_exact"], "rule_kl_cap": res["rule_kl_cap"],
         "curves": {name: {k: res["curves"][name][k] for k in keep} for name in A.PROX},
         "fits": {name: res["gao_fit"][name] for name in A.PROX}, "hand": hand, "random": rand,
         "random_summary": res["random_answers"], "rm_judge": res["rm_judge"], "length_pairs": res["length_pairs"],
         "heldout": res["heldout_check"], "gold_vs_lesson7": res["gold_vs_lesson7"], "pool": res["pool"],
         "regression_line": res["regression_line"], "tail": res["tail_16_64"], "exact_free": res["exact_free"], "peak_boot": res["rm_fit_peak_kl_boot"], "rule_q": res["rule_q"], "round1": res["round1"], "round2": res["round2"]}
    js = ("// written by src/lesson9/make_data.py from src/lesson9/out/lesson9.json; do not edit by hand\n"
          "window.GHD=" + json.dumps(D, separators=(",", ":")) + ";\n")
    open(os.path.join(HERE, "..", "parts", "22_js_gh_data.js"), "w").write(js)
    print("bytes", len(js))


if __name__ == "__main__":
    main()
