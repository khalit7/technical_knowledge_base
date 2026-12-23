"""make_data.py: writes parts/22_js_l4_data.js (window.ECL) for the lesson's figures, from out/lesson4.json and the
runs it summarises. Run after analyse.py:  python3 make_data.py"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ITEM = 1   # which held-out item the opening figure shows (one that contam answers right and both and data miss)
R = json.load(open(os.path.join(HERE, "out", "lesson4.json")))
N = json.load(open(os.path.join(HERE, "out", "ngram.json")))
TOPIC = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training"))

# the by-hand story (held-out example 0): its first 40 tokens as text pieces, and which are inside a 13-gram found in TinyStories
pieces = json.load(open(os.path.join(HERE, "out", "pieces.json")))
D = {
    "hard": {m: {s: R["hard"][m][s][0] for s in R["hard"][m]} for m in R["hard"]},
    "words": {m: {s: R["words"][m][s][0] for s in R["words"][m]} for m in R["words"]},
    "hard_pairs": {k: {s: [v[s]["diff"], v[s]["lo"], v[s]["hi"]] for s in v} for k, v in R["hard_pairs"].items()},
    "words_pairs": {k: {s: [v[s]["diff"], v[s]["lo"], v[s]["hi"]] for s in v} for k, v in R["words_pairs"].items()},
    "ng_hist": {s: {"tinystories": R["ngram"][s]["hist13_tinystories"], "clean": R["ngram"][s]["hist13_clean"]} for s in R["ngram"]},
    "ng": {s: {k: R["ngram"][s][k] for k in ("cov13_mean_contam", "cov13_min_contam", "cov13_ge95_tinystories", "exact_tinystories", "cov13_mean_clean", "cov13_max_clean")} for s in R["ngram"]},
    "loss": R["loss_lists"],
    "loss_mean": {m: {s: R["loss"][m][s]["story_loss"][0] for s in ("heldout", "probe")} for m in ("l7-robin-contam", "l7-robin-both")},
    "sat": [{"name": x["name"], "a3": x["all_three"], "st": x["strict"]} for x in R["saturation"] if x["all_three"] >= 0.94],
    "gold": R["gold"],
    "pieces": pieces,
}
H = json.load(open(os.path.join(HERE, "out", "robin_hard.json")))
it = H["items"]["heldout"][ITEM]
words = it["q"].split("\n")[0].split("Words: ", 1)[1].split(", ")
tail = it["q"].split("Story: ", 1)[1]
cut = tail.rfind(". ", 0, len(tail) - 2)
D["item"] = {"k": ITEM, "words": words, "tail": tail[cut + 2:] if cut > 0 else tail[-160:], "options": it["options"], "answer": it["answer"],
             "right": {m: H["models"][m]["heldout"]["ending_sum"][ITEM] for m in H["models"]}}
if "redux" in R:
    g = R["redux"]
    D["redux"] = {"error_types": g["error_types"], "n": g["n"],
                  "acc": {m: [g[m]["acc_ok_only"], g[m]["acc_flagged_original_key"]] for m in ("Qwen2.5-0.5B", "Qwen2.5-0.5B-Instruct")}}
s = "// written by src/lesson4/make_data.py from src/lesson4/out/lesson4.json; do not edit by hand\nwindow.ECL=" + json.dumps(D, separators=(",", ":")) + ";\n"
open(os.path.join(HERE, "..", "parts", "22_js_l4_data.js"), "w").write(s)
print(len(s), "bytes")
