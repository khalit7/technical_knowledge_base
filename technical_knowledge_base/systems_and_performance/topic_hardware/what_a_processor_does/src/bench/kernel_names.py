"""Which GPU kernel runs the course world's fp32 and bf16 8192 matmuls (TF32 off, as the world's bench.py sets it)?
Prints the profiler's kernel names; run under the bench lock from src/bench: sh ../../../src/world/gpu.sh <tag> $P kernel_names.py (P = the world's venv python)
Written for lesson 1's review round 2 (2026-12-18): the name says whether the fp32 matmul uses the lanes (sgemm/FFMA) or tensor cores."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/world"))
import bench as W
W.require_lock()
dev = W.setup_torch()
import torch
from torch.profiler import profile, ProfilerActivity
out = {}
for dt in (torch.float32, torch.bfloat16):
    a = torch.randn(8192, 8192, device=dev, dtype=dt); b = torch.randn(8192, 8192, device=dev, dtype=dt)
    a @ b; torch.cuda.synchronize()
    with profile(activities=[ProfilerActivity.CUDA]) as p:
        a @ b; torch.cuda.synchronize()
    names = sorted({e.name for e in p.events() if e.device_type.name == "CUDA"})
    out[str(dt)] = names
    print(dt, names)
print("allow_tf32", torch.backends.cuda.matmul.allow_tf32, "precision", torch.get_float32_matmul_precision())
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../runs/kernel_names.json"), "w"), indent=1)
