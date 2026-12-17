"""rft_buckets.py: does RFT only help on prompts robin-sft already solves? Held-out prompts grouped by how many of
robin-sft's 4 answers used all three words (0 to 4); all three for robin-sft, RFT and the controls in each group.
CPU, reads the world's evaluation samples:  $P rft_buckets.py   (writes out/rft_buckets.json)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C  # noqa: E402


def per_prompt(name):
    d = {}
    for r in map(json.loads, open(os.path.join(C.DATA, f"samples_{name}.jsonl"))):
        d.setdefault(r["prompt"], []).append(C.word_score(r["words"], r["text"])[1])
    return d


base = per_prompt("robin-sft")
out = {}
for name in ("robin-sft", "l8-rft", "l8-rft_control", "l8-rft_sameprompts"):
    if not os.path.exists(os.path.join(C.DATA, f"samples_{name}.jsonl")):
        continue
    pp = per_prompt(name); g = {}
    for p, v in base.items():
        g.setdefault(sum(v), []).append(sum(pp[p]) / len(pp[p]))
    out[name] = {str(k): {"prompts": len(v), "all_three": round(sum(v) / len(v), 3)} for k, v in sorted(g.items())}
json.dump(out, open(os.path.join(HERE, "out/rft_buckets.json"), "w"), indent=1)
print(json.dumps(out, indent=0))
