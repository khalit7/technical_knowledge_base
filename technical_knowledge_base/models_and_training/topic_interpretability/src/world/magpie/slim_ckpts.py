"""slim_ckpts.py <run> [--keep-fp32-until 2000]: store a run's checkpoints after step 2,000 (except the last) in bfloat16,
halving them (disk budget, 2027-01-01). The log-spaced early checkpoints (induction forms before step 2,000) and the last
stay float32. model.load() casts back to float32 on loading. Idempotent."""
import glob, os, sys, torch
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
run = sys.argv[1]; until = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
fs = sorted(glob.glob(os.path.join(IT, "magpie", "runs", run, "ckpt_*.pt")), key=lambda f: int(f.split("_")[-1][:-3]))
n = 0
for f in fs[:-1]:
    if int(f.split("_")[-1][:-3]) <= until: continue
    ck = torch.load(f, map_location="cpu")
    if next(iter(ck["model"].values())).dtype == torch.bfloat16: continue
    ck["model"] = {k: v.to(torch.bfloat16) for k, v in ck["model"].items()}; ck["dtype"] = "bfloat16"; torch.save(ck, f); n += 1
print(run, "converted", n)
