"""Section 4: how far each beta run's weights moved, the L2 distance of all weights from robin-sft, and how many training steps
were clipped (logged pre-clip gradient norm above 1; the norm logged is the single step's, every tenth step, in out/train_*.json). Writes out/weight_move.json."""
import json, sys, warnings
sys.path.insert(0, "../../src/world")
warnings.filterwarnings("ignore")
import torch
import common as C

ref = {k: v.float() for k, v in C.load("robin-sft", "cpu").state_dict().items()}
res = {}
for name, b in [("beta0.01", .01), ("beta0.03", .03), ("repro", .1), ("beta0.3", .3), ("beta1", 1.0)]:
    sd = C.load("l10-" + name, "cpu").state_dict()
    d = torch.sqrt(sum(((sd[k].float() - ref[k]) ** 2).sum() for k in ref)).item()
    rows = json.load(open(f"out/train_{name}.json"))["rows"]
    g = [r["grad_norm"] for r in rows]
    res[name] = {"beta": b, "l2_from_sft": round(d, 3), "grad_norm_min": min(g), "grad_norm_max": max(g),
                 "logged_windows_above_1": sum(x > 1 for x in g), "windows": len(g)}
    print(name, res[name])
json.dump(res, open("out/weight_move.json", "w"), indent=1)
