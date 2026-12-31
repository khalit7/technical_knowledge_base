"""Dummy runs for a dry run of the CPU scripts and a layout check (no GPU, no model): writes runs/gen.jsonl and
runs/judge_{1.5b,7b}.jsonl with the real files' shapes into a scratch folder given as argument (inputs linked from
~/kb_data/data/l17/inputs). Answers are made-up texts that exercise every checker path (right in \\boxed{}, right in
another form, a wrong number, no box, cut off); judge log-probabilities are random. Nothing here is a measurement.
usage: python3 l17_dummy.py <scratch dir>; then L17_W=<dir> L17_OUT=<dir>/out python3 l17_check.py (and l17_judge_sum.py)"""
import json, os, pathlib, random, sys
D = pathlib.Path(sys.argv[1]); W = pathlib.Path.home() / "kb_data/data/l17"
(D / "runs").mkdir(parents=True, exist_ok=True)
if not (D / "inputs").exists():
    os.symlink(W / "inputs", D / "inputs")
rng = random.Random(0)
P = [json.loads(l) for l in open(W / "inputs/prompts.jsonl")]
with open(D / "runs/gen.jsonl", "w") as f:
    for p in P:
        lab, k = p["label"], rng.choice([0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 8])
        S = []
        for i in range(8):
            if i < k:
                t = rng.choice([f"So the answer is \\boxed{{{lab}}}.", f"The result is {lab}, so \\boxed{{ {lab} }}",
                                f"Hence \\boxed{{{lab}.0}}", f"We get {lab}."])
            else:
                t = rng.choice(["So the answer is \\boxed{7}.", "Thus \\boxed{\\frac{1}{3}}", "Step 1: 12 + 5 = 17 and so on"])
            S.append({"text": "Dummy reasoning. " + t, "finish": rng.choice(["stop"] * 9 + ["length"]), "ntok": rng.randint(50, 2048)})
        f.write(json.dumps({"pid": p["pid"], "samples": S}) + "\n")
Q = [json.loads(l) for l in open(W / "inputs/pairs.jsonl")]
for tag in ("1.5b", "7b"):
    with open(D / f"runs/judge_{tag}.jsonl", "w") as f:
        for q in Q:
            for order in ("chosen_first", "rejected_first"):
                f.write(json.dumps({"id": q["id"], "order": order, "prompt_tokens": 500,
                                    "lpA": -rng.random() * 3, "lpB": -rng.random() * 3, "tok": "A"}) + "\n")
print("dummy runs in", D)
