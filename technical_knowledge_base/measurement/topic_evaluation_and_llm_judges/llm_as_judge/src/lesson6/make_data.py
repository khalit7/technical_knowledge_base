"""make_data.py: writes ../parts/40_js_l6_data.js (window.L6), the data of lesson 6's Reading figures, from
out/lesson6.json (analyse.py), judge_cache.jsonl, out/qwen_verdicts.json, $EVAL_L6 (items.json, padded.json,
qwen_raw.jsonl) and lesson 0's judged answers ($EVAL_L0/judged.json, its pointwise verdicts). Also writes
out/examples.json: every text the page quotes (the stories and the judges' replies), so the page's quotes are
checkable without the files outside the repo.
Run: python3 make_data.py
"""
import collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jobs as J  # noqa: E402

items, padded = J.load()
R = {e["p"]: e for e in items["robin"]}
A = json.load(open(os.path.join(HERE, "out/lesson6.json")))
L0 = os.environ.get("EVAL_L0", os.path.expanduser("~/kb_data/evaluation/l0"))
pw = {(r["source"], r["prompt"]): r["judge"] for r in json.load(open(os.path.join(L0, "judged.json")))}

C = collections.defaultdict(dict); CT = {}
for line in open(os.path.join(HERE, "judge_cache.jsonl")):
    r = json.loads(line)
    C[(r["set"], r["k"])][r["order"]] = r["verdict"]; CT[(r["set"], r["k"], r["order"])] = r["text"]
Q = collections.defaultdict(dict); QT = {}
for s, k, o, v in json.load(open(os.path.join(HERE, "out/qwen_verdicts.json")))["verdicts"]:
    Q[(s, k)][o] = v
for line in open(os.path.join(J.OUT, "qwen_raw.jsonl")):
    r = json.loads(line)
    if r["set"] == "main" and r["k"] == 35:
        QT[(r["set"], r["k"], r["order"])] = r["text"]


def xy(v, o):
    return {None: "n", "C": "t"}.get(v) or {(0, "A"): "x", (0, "B"): "y", (1, "A"): "y", (1, "B"): "x"}[(o, v)]


keys = A["pick"]["main"]
main = [[p, R[p]["dpo_rule"], R[p]["grpo_rule"], xy(C[("main", p)][0], 0), xy(C[("main", p)][1], 1),
         xy(Q[("main", p)][0], 0), xy(Q[("main", p)][1], 1)] for p in keys]


def rr(d):
    return [d["rate"], d["lo"], d["hi"]]


def pos(s):
    return {"o0": s["order0"], "o1": s["order1"], "comb": s["combined"], "inc": s["inconsistent"], "kinds": s["kinds"],
            "r0": rr(s["order0_rate"]), "r1": rr(s["order1_rate"]), "rc": rr(s["combined_rate"]), "n": s["n"]}


ex = {
    "p35": {"words": R[35]["words"], "dpo": R[35]["dpo"], "grpo": R[35]["grpo"],
            "claude": [CT[("main", 35, 0)], CT[("main", 35, 1)]], "qwen": [QT[("main", 35, 0)], QT[("main", 35, 1)]],
            "pointwise_dpo": pw[("robin-dpo", 35)], "pointwise_grpo": pw[("robin-grpo", 35)]},
    "pad0": {"orig": R[0]["dpo"], "padded": padded["0"], "claude": [CT[("pad", 0, 0)], CT[("pad", 0, 1)]]},
    "list0": {"claude": [CT[("list", 0, 0)], CT[("list", 0, 1)]]},
    "nobrake0": {"words": R[0]["words"], "text": R[0]["nobrake"], "dpo": R[0]["dpo"], "claude": [CT[("nobrake", 0, 0)], CT[("nobrake", 0, 1)]]},
}
json.dump(ex, open(os.path.join(HERE, "out/examples.json"), "w"), indent=1)

m = A["mtb"]
D = {
    "main": main,
    "claude": pos(A["main_claude"]), "qwen": pos(A["main_qwen_80"]), "qwen200": pos(A["main_qwen_200"]),
    "p35": {k: ex["p35"][k] for k in ("words", "dpo", "grpo")},
    "pad": {"claude": pos(A["pad_claude"]), "qwen": pos(A["pad_qwen_sameN"]), "words": A["pad_words"]},
    "list": {"claude": pos(A["list_claude"]), "qwen": pos(A["list_qwen_sameN"])},
    "nobrake": {"claude": pos(A["nobrake_claude"]), "qwen": pos(A["nobrake_qwen_sameN"]), "words": R[0]["words"],
                "text": R[0]["nobrake"]},
    "wording": {"claude": A["wording_claude"]["table"], "kc": A["wording_claude"]["kappa"], "kq": A["wording_qwen_200"]["kappa"]},
    "mtb": {"loo": m["loo80"], "loo370": m["loo370"], "pairs": {k: [m[k]["with_ties"], m[k]["without_ties"]] for k in
            ("humans80", "claude80", "gpt4_80", "qwen80", "humans370", "gpt4_370", "qwen370")}},
    "close": {"claude_mtb": [m["claude_pos_clear"], m["claude_pos_close"]], "qwen_mtb": [m["qwen_pos_clear"], m["qwen_pos_close"]]},
}
for k in ("claude", "qwen", "qwen200"):
    pass
out = "// written by src/lesson6/make_data.py from out/lesson6.json and the judges' verdicts; do not edit by hand\nwindow.L6=" + \
      json.dumps(D, separators=(",", ":")) + ";\n"
open(os.path.join(HERE, "../parts/40_js_l6_data.js"), "w").write(out)
print(len(out), "bytes")
