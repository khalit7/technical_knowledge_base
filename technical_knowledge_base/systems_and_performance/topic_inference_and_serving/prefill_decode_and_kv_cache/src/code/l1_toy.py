"""l1_toy.py: lesson 1's toy-server runs (the world's toy, Qwen2.5-0.5B-Instruct in plain PyTorch, bf16, GPU 0).

  cd src/code && KB_SCRATCH=<the bench lock folder> sh ../../../src/world/gpu.sh inf-l1 \
      ~/kb_data/inference/venv/bin/python -B l1_toy.py          (about 3 minutes)

What it measures (rough timings, medians of 3 repeats, one request at a time):
1. The cost of one more token at position n (the sequence so far has n tokens), two ways:
     no cache  the step re-runs all n + 1 tokens (stage i of the toy: s1_no_cache.py), so its time is a prefill of n + 1;
     KV cache  the step runs only the newest token against n kept keys and values (stage ii: s2_kv_cache.py).
   n = 64, 256, 512, 1024, 2048, 4096, 8192; 8 steps timed at each n, the median kept.
2. One whole answer, the world's toy run (512 random prompt tokens, 256 new tokens), both ways: total time.
3. The KV cache's size for the 0.5B, read off the toy's own cache tensors after a 512-token prefill.
Writes ../runs/l1_toy.json. Prompts: random token ids 1,000 to 100,000 (fixed seed 101).
"""
import json, os, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, os.path.join(WORLD, "toy"))
sys.path.insert(0, WORLD)
import torch
import serve_lib as S
from model import Qwen2, NAME, REV
from kv_cache import GrowingCache

S.require_lock()
torch.set_num_threads(8)
m = Qwen2(torch.bfloat16)
dev = m.device
rng = __import__("random").Random(101)
base = [rng.randrange(1000, 100000) for _ in range(8192 + 16)]


def sync_ms(f):
    torch.cuda.synchronize()
    t = time.perf_counter()
    r = f()
    torch.cuda.synchronize()
    return (time.perf_counter() - t) * 1e3, r


def step_no_cache(n):
    ids = torch.tensor([base[: n + 1]], device=dev)
    pos = torch.arange(n + 1, device=dev)[None]
    return sync_ms(lambda: m.forward(ids, pos))[0]


def steps_cached(n, k=8):
    cache = GrowingCache(m.layers)
    m.forward(torch.tensor([base[:n]], device=dev), torch.arange(n, device=dev)[None], cache)
    out = []
    for j in range(k):
        ids = torch.tensor([[base[n + j]]], device=dev)
        pos = torch.tensor([[n + j]], device=dev)
        out.append(sync_ms(lambda: m.forward(ids, pos, cache))[0])
    del cache
    return out


LENS = (64, 256, 512, 1024, 2048, 4096, 8192)
for _ in range(3):                                   # warm-up
    step_no_cache(256); steps_cached(256, 4)
res = {"setup": "Qwen2.5-0.5B-Instruct, bf16, the world's toy model (plain PyTorch, SDPA attention, no CUDA graph), "
                "GPU 0, one request; random prompt ids (seed 101); medians of 3 repeats; rough",
       "model": NAME, "revision": REV, "torch": torch.__version__, "gpu": torch.cuda.get_device_name(0),
       "per_position": {}}
for n in LENS:
    nc = [statistics.median(step_no_cache(n) for _ in range(8)) for _ in range(3)]
    kv = [statistics.median(steps_cached(n)) for _ in range(3)]
    res["per_position"][str(n)] = {"no_cache_ms": statistics.median(nc), "no_cache_reps": nc,
                                   "kv_ms": statistics.median(kv), "kv_reps": kv}
    print(n, res["per_position"][str(n)], flush=True)
    torch.cuda.empty_cache()


def whole(stage, P=512, N=256):
    ids = list(base[:P])
    cache = GrowingCache(m.layers) if stage == "kv" else None
    torch.cuda.synchronize()
    t = time.perf_counter()
    logits = m.forward(torch.tensor([ids], device=dev), torch.arange(P, device=dev)[None], cache)
    for s in range(N - 1):
        nxt = int(logits[0].argmax())
        ids.append(nxt)
        if cache is None:
            logits = m.forward(torch.tensor([ids], device=dev), torch.arange(len(ids), device=dev)[None])
        else:
            logits = m.forward(torch.tensor([[nxt]], device=dev), torch.tensor([[len(ids) - 1]], device=dev), cache)
    int(logits[0].argmax())
    torch.cuda.synchronize()
    return (time.perf_counter() - t) * 1e3, ids[P:]


w, toks = {}, {}
for stage in ("no_cache", "kv"):
    reps = [whole(stage) for _ in range(3)]
    w[stage] = {"total_ms": statistics.median(r[0] for r in reps), "reps_ms": [r[0] for r in reps]}
    toks[stage] = reps[0][1]
a, b = toks["no_cache"], toks["kv"]
w["tokens_compared"] = len(a)
w["identical_prefix_bf16"] = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), len(a))
res["whole_answer"] = {"prompt": 512, "new": 256, **w}
print("whole", w, flush=True)

cache = GrowingCache(m.layers)
m.forward(torch.tensor([base[:512]], device=dev), torch.arange(512, device=dev)[None], cache)
nbytes = sum(t.numel() * t.element_size() for t in cache.k + cache.v)
res["kv_bytes_512"] = nbytes
res["kv_bytes_per_token"] = nbytes / 512
res["kv_shape_layer0"] = list(cache.k[0].shape)
print("kv bytes", nbytes, nbytes / 512, cache.k[0].shape, flush=True)

out = os.path.join(HERE, "..", "runs", "l1_toy.json")
json.dump(res, open(out, "w"), indent=1)
print("saved", out)
