"""make_l0_data.py: writes the Reading tab's data part and the check's answers from out/ and the judged answers.

  parts/22_js_ev_data.js   window.EVD: the chain, the per-source counts, the examples, the answer sets, the run without KL
  parts/20_read_d.html     section 2's optional check: four real answers to grade, each with the rule's and the judge's verdicts
Reads out/rule.json, out/analysis.json and $EVAL_L0/judged.json (analyse.py). Plain Python, no model.
"""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.normpath(os.path.join(HERE, "../parts"))
OUT_BIG = os.environ.get("EVAL_L0", os.path.expanduser("~/kb_data/evaluation/l0"))
rule = json.load(open(os.path.join(HERE, "out/rule.json")))
an = json.load(open(os.path.join(HERE, "out/analysis.json")))
judged = {(x["source"], x["prompt"]): x for x in json.load(open(os.path.join(OUT_BIG, "judged.json")))}

ED = "\u2014"
def clean(t):
    assert ED not in t, "an answer contains an em-dash: escape it and tell Khalid"
    return t.strip()

NAMES = {"gold": "gold stories", "robin-sft": "robin-sft", "robin-dpo": "robin-dpo", "robin-grpo": "robin-grpo",
         "beta0-s100": "no brake, step 100", "beta0-s400": "no brake, step 400"}
SUBS = {"gold": "the dataset's own", "robin-sft": "after SFT", "robin-dpo": "after DPO", "robin-grpo": "GRPO, braked",
        "beta0-s100": "GRPO, no brake", "beta0-s400": "GRPO, no brake"}
def ex(src, p):
    x = judged[(src, p)]
    return {"model": NAMES[src] if src != "gold" else "gold story", "words": x["words"], "text": clean(x["text"]),
            "rule_pass": x["rule_pass"], "rule_words": x["rule_words"], "judge": x["judge"]}

D = {
    "chain": [{"name": n, "rule": rule[n]["all_three"]} for n in ("robin-base", "robin-sft", "robin-dpo", "robin-grpo")],
    "gold": rule["gold"]["all_three"],
    "one": ex("robin-grpo", 0),
    "src": [dict(key=s, label=NAMES[s], sub=SUBS[s], n=v["n"], rule=v["rule_pass"], good=v["judge_good"]) for s, v in an["per_source"].items()],
    "ex": {"fpass": ex("beta0-s400", 5), "ffail": ex("gold", 60)},
    "rel": [{"name": n, "all": rule[n]["all_three"], "sets": rule[n]["by_sample"]} for n in ("robin-sft", "robin-dpo", "robin-grpo")],
    "series": an["no_kl_series"],
    "gold_all": an["gold_all"],
}
D["one"]["model"] = "robin-grpo"
with open(os.path.join(PARTS, "22_js_ev_data.js"), "w") as f:
    f.write("// written by src/lesson0/make_l0_data.py from src/lesson0/out/ and the judged answers; do not edit by hand\n")
    f.write("window.EVD=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n")

# the optional check: four answers, in this order, graded by the reader before the verdicts are shown
PICKS = [("robin-dpo", 85), ("beta0-s400", 0), ("gold", 180), ("robin-sft", 170)]
LETTERS = "ABCD"
h = ['<details class="ev-why" id="ev-glance"><summary>Be the person: grade four real answers yourself (optional, about 4 minutes)</summary>',
     '<p>For each answer, decide before you open its verdicts: does it use the three words, and does it read well? '
     'The answers come from different sources, named under each verdict.</p>']
for L, (s, p) in zip(LETTERS, PICKS):
    x = ex(s, p)
    paras = "".join(f"<p>{html.escape(t)}</p>" for t in x["text"].split("\n") if t.strip())
    who = "a gold story, the dataset's own story for this request" if s == "gold" else {"robin-dpo": "robin-dpo", "robin-sft": "robin-sft",
          "beta0-s400": "the GRPO run without its brake, after 400 training steps (section 5)"}[s]
    missing = [w for w, u in zip(x["words"], x["rule_words"]) if not u]
    rv = "pass: all three words found" if x["rule_pass"] else "fail: " + ", ".join(f'"{w}" not found' for w in missing)
    if any("-" in w for w in missing):   # the rule splits the answer into words of letters and apostrophes
        rv += ' (the rule splits the answer at the hyphen into "ice" and "cream", so the required "ice-cream" never matches)'
        assert missing == ["ice-cream"], missing
    jv = ("good" if x["judge"]["good"] else "not good") + ". " + html.escape(x["judge"]["reason"])
    h.append(f'<div class="ev-pick" id="ev-pick-{L.lower()}"><p><b>Answer {L}.</b> Words: {html.escape(", ".join(x["words"]))}</p>'
             f'<div class="ev-story">{paras}</div>'
             f'<details><summary>Answer {L}: the verdicts</summary><p><b>Word rule:</b> {rv}. <b>Judge:</b> {jv} '
             f'<b>Source:</b> {who}.</p></details></div>')
h.append("</details>")
open(os.path.join(PARTS, "20_read_d.html"), "w").write("<!-- written by src/lesson0/make_l0_data.py; do not edit by hand -->\n" + "\n".join(h) + "\n")
print("ok", len(json.dumps(D)), "bytes of data")
