"""make_data.py: writes parts/22_js_l0_data.js (window.L0D), the Reading tab's data, from the world's numbers.json and
figdata.js, this folder's groups.json and cheap.json, and one DPO pair from the world's pair file (outside the repo).
Nothing is computed here but selections and rounding for display; every number keeps its source.

  cd src/world && OMP_NUM_THREADS=4 nice -n 15 $P ../l0/make_data.py
"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "world"))
import common as C

W = os.path.join(H, "..", "world")
num = json.load(open(os.path.join(W, "numbers.json")))
fs = open(os.path.join(W, "figdata.js")).read()
fig = json.loads(fs[fs.index("{"):fs.rindex("}") + 1])
groups = json.load(open(os.path.join(H, "groups.json")))
cheap = json.load(open(os.path.join(H, "cheap.json")))

ck = num["checkpoints"]
order = ["robin-base", "robin-sft", "robin-dpo", "robin-grpo"]
table = {k: {f: ck[k][f] for f in ("heldout_loss", "word_use", "all_three", "answer_tokens", "ended")} for k in order}
samples = {k: ck[k]["lesson0"] for k in order}
plain = ck["robin-base"]["lesson0_plain"]

# one DPO pair for section 4
# (since review round 5: the pair dpo_scan.py chose, chosen answer up and rejected down, median margin of such pairs)
k = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dpo_scan.json")))["pick"]["line_index"]
e = json.loads(open(os.path.join(C.DATA, "dpo_pairs.jsonl")).read().splitlines()[k])
a, b = C.story_of(e["chosen"]), C.story_of(e["rejected"])
pair = {"i": e["i"], "line_index": k, "words": e["words"], "chosen": a, "rejected": b,
        "used": [sum(C.words_used(e["words"], a)), sum(C.words_used(e["words"], b))]}

ex = groups["example"]
out = {"_source": "src/l0/make_data.py from src/world/numbers.json, src/world/figdata.js, src/l0/groups.json, src/l0/cheap.json and the world's dpo_pairs.jsonl",
       "order": order, "table": table, "samples": samples, "plain": plain,
       "floors": num["floors"], "base": {k: num["robin_base"][k] for k in ("params", "steps", "tokens", "tokens_per_step", "init_heldout_loss", "final_train_loss", "final_heldout_loss", "rough_wall_s", "approx_train_flops")},
       "train": fig["curves"]["robin-base"]["train"], "tokens": fig["tokens"],
       "pair": pair,
       "groups": {k: {f: v[f] for f in ("all_three_rate", "groups_all_0", "groups_all_1", "groups_mixed")} for k, v in groups["checkpoints"].items()},
       "group_example": {"words": ex["words"], "rewards": ex["rewards"], "texts": ex["texts"]},
       "cheap": cheap}
dst = os.path.join(H, "..", "parts", "22_js_l0_data.js")
open(dst, "w").write("// written by src/l0/make_data.py; do not edit by hand\nwindow.L0D=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
print("pair", pair and pair["i"], pair and pair["words"], "bytes", os.path.getsize(dst))
