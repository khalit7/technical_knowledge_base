"""kaplan.py: a run read part-way through a longer schedule against a run planned for that length (section 2's aside).

  sh ../../src/world/gpu.sh l4 <world venv python> kaplan.py

robin-base (the world's run) logged a quick held-out loss (the first 512 validation windows) every 1,000 steps of its
one-epoch cosine schedule. Each robin run of the sweep stopped at its own budget with a schedule planned for its own
length. Here each sweep robin checkpoint gets the same quick estimate (512 windows), and robin-base's log is read at
the same token count (linear interpolation between its two nearest log points, which are 16,384,000 tokens apart).
Writes out/kaplan.json.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import torch
import common as C

C.set_deterministic()
nb = json.load(open(os.path.join(HERE, "../../src/world/numbers.json")))
log = sorted((int(k), v) for k, v in nb["robin_base"]["heldout_loss_by_tokens"].items())
out = []
for budget in ("1e15", "3e15", "1e16", "3e16"):
    name = "robin_" + budget
    r = json.load(open(os.path.join(HERE, "out/sweep", name + ".json")))
    D = r["tokens"]
    if D < log[0][0]:
        continue
    for (t0, l0), (t1, l1) in zip(log, log[1:]):
        if t0 <= D <= t1:
            base = l0 + (l1 - l0) * (D - t0) / (t1 - t0)
            break
    ck = torch.load(os.path.join(C.CKPT, "l4", name + ".pt"), map_location="cpu", weights_only=True)
    m = C.GPT(C.config("robin")); m.load_state_dict(ck["model"]); m = m.cuda()
    own = C.heldout_loss(m, 512)
    out.append({"run": name, "tokens": D, "own_schedule_512": round(own, 5), "robin_base_log_512": round(base, 5),
                "gap": round(base - own, 5), "full_heldout_own": r["heldout_loss"]})
    print(out[-1], flush=True)
json.dump(out, open(os.path.join(HERE, "out/kaplan.json"), "w"), indent=1)
