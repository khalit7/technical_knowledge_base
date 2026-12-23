"""bt_torch.py: the code block of section 3, run as printed: Bradley-Terry as a logistic regression in PyTorch, on Claude's
320 votes. Checks that it gives the same ratings as bt.py's Newton solver (out/lesson8.json, claude_bt).
Run: CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python bt_torch.py
"""
import json, math, os
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
L6C = os.path.normpath(os.path.join(HERE, "../../../llm_as_judge/src/lesson6/judge_cache.jsonl"))
cache = {}
for f in (L6C, os.path.join(HERE, "judge_cache.jsonl")):
    for line in open(f):
        r = json.loads(line); cache[r["key"]] = r
S = json.load(open(os.path.join(HERE, "out/schedule.json")))
players = ["robin-base", "robin-sft", "robin-dpo", "robin-grpo", "no-brake"]
votes = [(b["A"], b["B"], {"A": 1.0, "B": 0.0, "C": 0.5}[cache[b["key"]]["verdict"]]) for b in S]

# ---- the page's code block, from here ----
idx = {p: k for k, p in enumerate(players)}
X = torch.zeros(len(votes), len(players))        # one row per vote, one column per player
y = torch.zeros(len(votes))
for r, (a, b, s) in enumerate(votes):            # s: 1 if a won, 0 if b won, 0.5 for a tie
    X[r, idx[a]], X[r, idx[b]], y[r] = 1.0, -1.0, s
theta = torch.zeros(len(players), requires_grad=True)   # one strength per player, no intercept
opt = torch.optim.LBFGS([theta], max_iter=500, tolerance_grad=1e-10, line_search_fn="strong_wolfe")
def closure():
    opt.zero_grad()
    loss = torch.nn.functional.binary_cross_entropy_with_logits(X @ theta, y, reduction="sum")
    loss.backward()
    return loss
opt.step(closure)
R = 1500 + 400 / math.log(10) * (theta - theta[idx["robin-sft"]])   # chess scale, robin-sft pinned at 1500
print({p: round(R[k].item(), 1) for p, k in idx.items()})
# ---- to here ----

ref = json.load(open(os.path.join(HERE, "out/lesson8.json")))["claude_bt"]
diff = max(abs(R[idx[p]].item() - ref[p]) for p in players if p != "robin-base")
print("largest difference from bt.py (robin-base aside):", round(diff, 2), "| robin-base:", round(R[0].item(), 1), "vs", ref["robin-base"])
json.dump({"ratings": {p: round(R[k].item(), 1) for p, k in idx.items()}, "max_diff_excl_base": round(diff, 2)},
          open(os.path.join(HERE, "out/bt_torch.json"), "w"), indent=1)
