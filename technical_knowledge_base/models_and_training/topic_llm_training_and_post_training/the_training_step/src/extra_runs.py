"""extra_runs.py: two questions from review round 2 (lesson 1, sections 7 and 8). Writes out/extra_runs.json.
Run from this folder (GPU, under the bench lock): sh ../../src/world/gpu.sh l1 <world venv python> extra_runs.py
1. Why ramp up rather than start at a smaller rate? wren, 1,000 steps, seed 0, no warmup, peaks 0.0003 and 0.001
   (cosine to 10% as always), against the warmup run at 0.003 (out/runs.json); and 0.001 with warmup 300, the
   comparison that isolates the peak (review round 3).
2. Does forgetting to divide by the number of micro-batches (4) change the training? The same run as the warmup run,
   with every gradient multiplied by 4 before clipping (exactly what 4 micro-batches without the division give).
"""
import json, os, time
import numpy as np, torch
import trace_step as TS
from trace_step import C, PT, r, batch_for, heldout
from spike import make, step


def run(peak, warmup, factor=1.0, steps=1000, seed=0):
    tr = C.load_bin("train"); perm = np.random.default_rng(seed).permutation((len(tr) - 1) // TS.T)
    model, opt = make(seed, peak); rows = []; clipped = 0
    for k in range(steps):
        l, gn, mv = step(model, opt, batch_for(k, perm, tr), PT.lr_at(k, steps, peak, warmup, "cosine"), 1.0, factor)
        clipped += gn > 1.0
        rows.append([k + 1, r(l, 5), r(gn, 4), r(mv, 4)])
    out = {"peak": peak, "warmup": warmup, "factor": factor, "rows": rows, "clipped_steps": int(clipped),
           "heldout": r(heldout(model, False), 5)}
    print(peak, warmup, factor, out["heldout"], clipped, flush=True)
    return out


if __name__ == "__main__":
    out = {"small_peak_no_warmup": [run(3e-4, 0), run(1e-3, 0)], "no_divide_x4": run(3e-3, 300, 4.0),
           "reference_warm300": run(3e-3, 300), "warm300_lr1e-3": run(1e-3, 300), "torch": torch.__version__}
    json.dump(out, open(os.path.join(TS.OUT, "extra_runs.json"), "w"))
    print("extra written", flush=True)
