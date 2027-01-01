"""Recompute the cheap canonical numbers and compare them with numbers.json.
  counts:   pages per stage from the id lists; FineWeb rows; recipe token counts (file sizes)
  hashes:   tokenizer.json sha256; the downloaded files' sha256 (meta/manifest.json, with --files: slow)
  rerun:    the per-page stages on WARC ix 0 from scratch, compared with the saved id list (CPU, about a minute)
  eval:     with --gpu, a short evaluation of the saved fineweb_s0 checkpoint against its saved final numbers
            (card 1, under the gpu1 lock: run it through scripts/gpu_run.sh)
usage: check_world.py [--files] [--gpu]      exit 1 on any difference"""
import hashlib, json, os, sys, tempfile
import numpy as np, pandas as pd, pyarrow.parquet as pq
import world, tokenizer as TK

N = json.load(open(os.path.join(world.HERE, "numbers.json"))); bad = []
def same(what, a, b, tol=0):
    ok = abs(a - b) <= tol if isinstance(a, (int, float)) and isinstance(b, (int, float)) else a == b
    print(("ok  " if ok else "DIFF"), what, a, "" if ok else f"!= {b}"); ok or bad.append(what)

# counts from the id lists
for r in ["first", "first_wet"]:
    for st in N["pipeline"][r][1:]:
        p = world.path("ids", r, f"{st['stage']}.kept.parquet")
        if os.path.exists(p): same(f"{r} {st['stage']} kept", len(world.kept(r, st["stage"])), st["kept"])
for name, v in N["recipes"].items():
    same(f"recipe {name} tokens", os.path.getsize(world.path("tok", name + ".bin")) // 2, v["tokens"])
same("tokenizer sha256", hashlib.sha256(open(TK.FILE, "rb").read()).hexdigest(), N["tokenizer"]["sha256"])
if "--files" in sys.argv:
    for f, m in json.load(open(world.path("meta", "manifest.json"))).items():
        h = hashlib.sha256()
        with open(world.path(f), "rb") as fh:
            for b in iter(lambda: fh.read(1 << 22), b""): h.update(b)
        same("sha256 " + f, h.hexdigest(), m["sha256"])

# rerun the per-page stages on WARC 0 into a temporary folder and compare
with tempfile.TemporaryDirectory() as tmp:
    import subprocess
    os.makedirs(os.path.join(tmp, "pool"), exist_ok=True)
    for kind in ("warc", "wet"):
        os.makedirs(os.path.join(tmp, "pool", kind)); os.symlink(world.path("pool", kind, "000.parquet"), os.path.join(tmp, "pool", kind, "000.parquet"))
    os.symlink(world.path("models"), os.path.join(tmp, "models")); os.symlink(world.path("meta"), os.path.join(tmp, "meta"))
    env = dict(os.environ, DC_WORLD=tmp, DC_KIND="warc", OMP_NUM_THREADS="1")
    subprocess.run([sys.executable, "-B", os.path.join(world.HERE, "pipeline", "run_per_warc.py"), "0"], env=env, check=True, capture_output=True)
    a = pq.read_table(os.path.join(tmp, "ids", "first", "per_warc", "000.parquet")).to_pandas()
    b = pq.read_table(world.path("ids", "first", "per_warc", "000.parquet")).to_pandas()
    same("rerun WARC 0: same stage and reason for every page", bool((a[["doc", "stage", "reason"]].values == b[["doc", "stage", "reason"]].values).all()), True)

if "--gpu" in sys.argv:
    import torch, eval as E
    from sparrow import Sparrow, SparrowConfig
    run = json.load(open(world.path("runs", "fineweb_s0", "result.json")))
    m = Sparrow(SparrowConfig(**run["config"])).cuda()
    m.load_state_dict({k: v.float() for k, v in torch.load(world.path("runs", "fineweb_s0", "model.pt")).items()})
    r = E.Bench(tests=["sciq"], refs=["c4_domains"]).run(m)
    # the saved model is bf16-rounded, so allow a small difference
    same("fineweb_s0 bpb c4_domains", round(r["bpb_c4_domains"], 3), round(run["final"]["bpb_c4_domains"], 3), 0.003)
    same("fineweb_s0 sciq acc", round(r["sciq_acc"], 3), round(run["final"]["sciq_acc"], 3), 0.01)
print("FAIL" if bad else "ALL OK", len(bad), "differences"); sys.exit(1 if bad else 0)
