"""m_l0_names.py: which kernels the 0.5B guest's matrix multiplications are, at batch 1 and batch 64 (GPU 0).

For one graph replay of the decode step (world/token_lib.Step, static cache) at each batch, the PyTorch profiler's kernels
that world/token_lib.classify() calls "matmul", grouped by name: how many, their summed time, and whether the name marks a
tensor-core kernel ("tensorop", "wmma", "mma" or "hmma" in it). At batch 1 also each matmul kernel in launch order, matched
to its weight matrix (each layer runs q, k, v, o, gate, up, down; then the output layer), with the matrix's bytes and the
read speed bytes / kernel time, grouped by matrix shape. No step timing is taken here; only names, counts and kernel times.
Run under the bench lock from this folder:
  sh ../world/gpu.sh hw-l0 ~/kb_data/hardware/venv/bin/python m_l0_names.py      # under a minute
Writes out/names.json.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "world"))
import torch  # noqa: E402

import bench as W  # noqa: E402
import token_lib as T  # noqa: E402

TC_MARKS = ("tensorop", "wmma", "hmma", "_mma", "mma_")


def names(fn):
    from torch.profiler import ProfilerActivity, profile
    fn(); torch.cuda.synchronize()
    with profile(activities=[ProfilerActivity.CUDA]) as pr:
        fn(); torch.cuda.synchronize()
    groups = {}
    for e in pr.events():
        if e.device_type.name != "CUDA" or T.classify(e.name) != "matmul":
            continue
        g = groups.setdefault(e.name[:160], {"kernels": 0, "us": 0.0})
        g["kernels"] += 1; g["us"] += e.device_time
    rows = [{"name": k, "kernels": v["kernels"], "us": v["us"], "tensor_core_name": any(m in k.lower() for m in TC_MARKS)}
            for k, v in sorted(groups.items(), key=lambda kv: -kv[1]["us"])]
    seq = [{"name": e.name[:60], "us": e.device_time} for e in sorted(
        [e for e in pr.events() if e.device_type.name == "CUDA" and T.classify(e.name) == "matmul"], key=lambda e: e.time_range.start)]
    return {"seq": seq, "matmul_kernels": sum(r["kernels"] for r in rows), "matmul_us": sum(r["us"] for r in rows), "by_name": rows}


def main():
    W.require_lock()
    if not W.gpu_ready():
        sys.exit("GPU 0 is busy; not measuring")
    W.setup_torch()
    model = T.load("qwen0.5b")
    out = {"what": __doc__.strip().splitlines()[0], "env": W.environment(), "batch": {}}
    for b in (1, 64):
        st = T.Step(model, b).capture()
        out["batch"][str(b)] = names(st.graph)
        if b > 1:
            out["batch"][str(b)].pop("seq")
    c = model.config
    hd = c.hidden_size // c.num_attention_heads
    shapes = {"q": (c.hidden_size, c.hidden_size), "k": (c.hidden_size, c.num_key_value_heads * hd),
              "v": (c.hidden_size, c.num_key_value_heads * hd), "o": (c.hidden_size, c.hidden_size),
              "gate": (c.hidden_size, c.intermediate_size), "up": (c.hidden_size, c.intermediate_size),
              "down": (c.intermediate_size, c.hidden_size)}
    order = [k for _ in range(c.num_hidden_layers) for k in ("q", "k", "v", "o", "gate", "up", "down")] + ["output layer"]
    seq = out["batch"]["1"].pop("seq")
    assert len(seq) == len(order), (len(seq), len(order))
    shapes["output layer"] = (c.hidden_size, c.vocab_size)
    by = {}
    for k, s in zip(order, seq):
        r, co = shapes[k]
        g = by.setdefault(k, {"matrix_mb": r * co * 2 / 1e6, "kernels": 0, "us": 0.0, "names": set()})
        g["kernels"] += 1; g["us"] += s["us"]; g["names"].add(s["name"])
    for g in by.values():
        g["gb_per_s"] = g["matrix_mb"] * g["kernels"] / g["us"] * 1e3  # MB per us = 1,000 GB/s
        g["us_each"] = g["us"] / g["kernels"]; g["names"] = sorted(g["names"])
    out["batch1_by_matrix"] = by
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with open(os.path.join(HERE, "out", "names.json"), "w") as f:
        json.dump(W._clean(out), f, indent=1)
    for k, g in out["batch1_by_matrix"].items():
        print(f"{k:13s} {g['matrix_mb']:7.2f} MB x{g['kernels']:3d}  {g['us_each']:7.2f} us each  {g['gb_per_s']:7.0f} GB/s  {g['names']}")
    for b, r in out["batch"].items():
        print(f"batch {b}: {r['matmul_kernels']} matmul kernels, {r['matmul_us']:.0f} us")
        for x in r["by_name"]:
            print(f"  {x['kernels']:4d} {x['us']:8.1f} us  tc={x['tensor_core_name']}  {x['name'][:120]}")


if __name__ == "__main__":
    main()
