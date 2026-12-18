"""m_l0_issue.py: lesson 0's one extra measurement on the bench (GPU 0), on top of the world's canonical runs.

Who waits for whom in the 0.5B guest's eager decode step (batch 1, static cache; world/token_lib.Step):
  issue_ms   the time until the Python call returns, the GPU's queue empty at the start (the CPU's share: running the
             model's Python code and launching its kernels);
  wall_ms    the same call followed by torch.cuda.synchronize() (until the GPU has finished too);
  graph      the same for one replay of the step's CUDA graph;
  kernels    the eager step's kernels from the PyTorch profiler: how many run under 2, 5 and 20 us, and their summed time.
Run under the bench lock from this folder:
  sh ../world/gpu.sh hw-l0 ~/kb_data/hardware/venv/bin/python m_l0_issue.py      # about 1 minute
Writes out/issue.json. Timings are rough (5 repeats of 200 calls; median of the per-call medians), with the clock and power.
"""
import json, os, statistics, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "world"))
import torch  # noqa: E402

import bench as W  # noqa: E402
import token_lib as T  # noqa: E402


def per_call(fn, n=200, repeats=5):
    """Each call starts with an empty GPU queue: issue = until fn returns, wall = until the GPU is done."""
    issue, wall = [], []
    for _ in range(repeats):
        a, b = [], []
        for _ in range(n):
            torch.cuda.synchronize()
            t0 = time.perf_counter(); fn(); t1 = time.perf_counter(); torch.cuda.synchronize(); t2 = time.perf_counter()
            a.append((t1 - t0) * 1e3); b.append((t2 - t0) * 1e3)
        issue.append(statistics.median(a)); wall.append(statistics.median(b))
    return {"issue_ms": W.stats(issue), "wall_ms": W.stats(wall)}


def main():
    W.require_lock()
    if not W.gpu_ready():
        sys.exit("GPU 0 is busy; not measuring")
    W.setup_torch()
    model = T.load("qwen0.5b")
    step = T.Step(model, 1)
    W.spin_up()
    out = {"what": __doc__.strip().splitlines()[0], "env": W.environment()}
    with W.Telemetry() as tel:
        for _ in range(20):
            step.eager()
        t0 = time.time(); out["eager"] = per_call(step.eager); out["eager"]["telemetry"] = tel.window(t0, time.time())
        step.capture()
        t0 = time.time(); out["graph"] = per_call(step.graph); out["graph"]["telemetry"] = tel.window(t0, time.time())
        # back-to-back eager calls (the canonical way: the CPU runs ahead of the GPU)
        out["eager_back_to_back"] = W.measure(step.eager, telemetry=tel, what="eager step, calls back to back")
    from torch.profiler import ProfilerActivity, profile
    step.eager(); torch.cuda.synchronize()
    with profile(activities=[ProfilerActivity.CUDA]) as pr:
        step.eager(); torch.cuda.synchronize()
    ks = [e.device_time for e in pr.events() if e.device_type.name == "CUDA"]
    cats = {}
    for e in pr.events():
        if e.device_type.name == "CUDA":
            c = T.classify(e.name); cats.setdefault(c, []).append(e.device_time)
    bins = [(0, 2), (2, 5), (5, 20), (20, 1e9)]
    out["kernels"] = {"n": len(ks), "sum_us": sum(ks), "median_us": statistics.median(ks),
                      "bins": [{"lo_us": lo, "hi_us": hi if hi < 1e9 else None, "n": sum(lo <= k < hi for k in ks),
                                "us": sum(k for k in ks if lo <= k < hi)} for lo, hi in bins],
                      "by_category": {c: {"n": len(v), "sum_us": sum(v), "median_us": statistics.median(v), "max_us": max(v)} for c, v in cats.items()}}
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with open(os.path.join(HERE, "out", "issue.json"), "w") as f:
        json.dump(W._clean(out), f, indent=1)
    e, g = out["eager"], out["graph"]
    print(f"eager: issue {e['issue_ms']['median']:.2f} ms, wall {e['wall_ms']['median']:.2f} ms; graph: issue {g['issue_ms']['median']:.3f} ms, wall {g['wall_ms']['median']:.2f} ms;"
          f" back to back {out['eager_back_to_back']['us_median']/1e3:.2f} ms; kernels {len(ks)}, sum {sum(ks)/1e3:.2f} ms, median {statistics.median(ks):.2f} us")
    print(json.dumps(out["kernels"], indent=1))


if __name__ == "__main__":
    main()
