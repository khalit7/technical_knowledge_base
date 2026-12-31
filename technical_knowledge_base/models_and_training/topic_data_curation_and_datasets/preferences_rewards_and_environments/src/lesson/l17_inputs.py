"""Lesson 17 (CPU, no model run): facts about the inputs that need no GPU -> ../data/out/inputs.json.
  - MATH labels: integers against the rest (the checker comparison is made within MATH, so difficulty and source
    are the same on both sides; expert read v1, 2026-12-30); DAPO labels for reference.
  - UltraFeedback pairs: how often the chosen answer is the longer one (characters), with a Wilson 95% interval.
  - judge prompts: their length in tokens for each judge's tokenizer, both orders (the judge job skips any above 12,000).
The judge prompt text is read from l17_gpu.py's source (not imported: that would load vLLM).
Run: ~/kb_data/data/l17/venv/bin/python -B l17_inputs.py"""
import ast, json, math, os, pathlib, re
W = pathlib.Path(os.environ.get("L17_W") or pathlib.Path.home() / "kb_data/data/l17")
OUT = pathlib.Path(os.environ.get("L17_OUT") or pathlib.Path(__file__).resolve().parent.parent / "data/out")
HERE = pathlib.Path(__file__).resolve().parent
INT = re.compile(r"-?\d+")


def wilson(k, n, z=1.959964):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


src = ast.parse(open(HERE / "l17_gpu.py").read())
C = {t.targets[0].id: ast.literal_eval(t.value) for t in src.body if isinstance(t, ast.Assign) and isinstance(t.targets[0], ast.Name)
     and t.targets[0].id in ("JUDGE_SYS", "JUDGE_USER", "MODELS")}
P = [json.loads(l) for l in open(W / "inputs/prompts.jsonl")]
Q = [json.loads(l) for l in open(W / "inputs/pairs.jsonl")]
out = {}
for s in ("dapo", "math"):
    L = [p["label"].strip() for p in P if p["source"] == s]
    out[f"{s}_int"] = sum(bool(INT.fullmatch(l)) for l in L)
    out[f"{s}_nonint"] = len(L) - out[f"{s}_int"]
    out[f"{s}_nonint_labels"] = [l for l in L if not INT.fullmatch(l)]
k = sum(len(q["chosen"]) > len(q["rejected"]) for q in Q)
out["pairs"] = len(Q); out["label_chosen_longer"] = k; out["label_chosen_longer_ci"] = [round(x, 4) for x in wilson(k, len(Q))]
from transformers import AutoTokenizer
HUB = pathlib.Path.home() / ".cache/huggingface/hub"
for tag, (repo, rev) in C["MODELS"].items():
    tok = AutoTokenizer.from_pretrained(str(HUB / ("models--" + repo.replace("/", "--")) / "snapshots" / rev))
    n = []
    for q in Q:
        for a, b in ((q["chosen"], q["rejected"]), (q["rejected"], q["chosen"])):
            m = [{"role": "system", "content": C["JUDGE_SYS"]}, {"role": "user", "content": C["JUDGE_USER"].format(prompt=q["prompt"], a=a, b=b)}]
            n.append(len(tok.encode(tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True), add_special_tokens=False)))
    out[f"judge_tokens_{tag}"] = {"max": max(n), "over_12000": sum(x > 12000 for x in n)}
OUT.mkdir(parents=True, exist_ok=True)
json.dump(out, open(OUT / "inputs.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if not k.endswith("_labels")}))
