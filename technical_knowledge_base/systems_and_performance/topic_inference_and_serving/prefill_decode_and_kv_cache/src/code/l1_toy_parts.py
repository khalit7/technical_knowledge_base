"""l1_toy_parts.py: where the toy's cached decode step goes at long contexts (Qwen2.5-0.5B-Instruct, bf16, GPU 0).

  cd src/code && KB_SCRATCH=<the bench lock folder> sh ../../../src/world/gpu.sh inf-l1 \
      ~/kb_data/inference/venv/bin/python -B l1_toy_parts.py          (about 1 minute)

The toy's cached step (world toy/model.py with toy/kv_cache.py GrowingCache) does, in each of its 24 layers, three things
whose cost grows with the context n: (a) torch.cat appends the new key and value to the kept ones, copying the whole
layer cache into a new tensor; (b) repeat_interleave copies the 2 key-value heads 7 times, to 14, for attention;
(c) scaled_dot_product_attention reads them for the one new query. This script times (a), (b) and (c) alone, 24 times
over (one per layer), on tensors of the toy's shapes, at n = 512, 2,048, 4,096 and 8,192, beside the whole cached step
measured by l1_toy.py. GPU time with CUDA events, median of 50 runs after warm-up, 3 repeats. Rough.
Writes ../runs/l1_toy_parts.json.
"""
import json, math, os, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import torch, torch.nn.functional as F
import serve_lib as S

S.require_lock()
torch.set_num_threads(8)
dev, dt = "cuda", torch.bfloat16
LAYERS, KVH, QH, HD = 24, 2, 14, 64


def gpu_ms(f, reps=50):
    for _ in range(5):
        f()
    ts = []
    for _ in range(reps):
        a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        a.record(); f(); b.record(); torch.cuda.synchronize()
        ts.append(a.elapsed_time(b))
    return statistics.median(ts)


res = {"setup": __doc__.split("\n\n", 1)[1].split("Writes")[0].strip(), "torch": torch.__version__, "by_n": {}}
for n in (512, 2048, 4096, 8192):
    k_old = [torch.randn(1, KVH, n, HD, device=dev, dtype=dt) for _ in range(LAYERS)]
    v_old = [torch.randn(1, KVH, n, HD, device=dev, dtype=dt) for _ in range(LAYERS)]
    k_new = torch.randn(1, KVH, 1, HD, device=dev, dtype=dt)
    q = torch.randn(1, QH, 1, HD, device=dev, dtype=dt)
    kk = [torch.cat([k_old[i], k_new], 2) for i in range(LAYERS)]
    kr = [kk[i].repeat_interleave(7, 1) for i in range(LAYERS)]
    mask = torch.ones(1, n + 1, dtype=torch.bool, device=dev)

    def cat():
        for i in range(LAYERS):
            torch.cat([k_old[i], k_new], 2); torch.cat([v_old[i], k_new], 2)

    def rep():
        for i in range(LAYERS):
            kk[i].repeat_interleave(7, 1); kk[i].repeat_interleave(7, 1)

    def att():
        for i in range(LAYERS):
            F.scaled_dot_product_attention(q, kr[i], kr[i], attn_mask=mask, scale=1 / math.sqrt(HD))

    row = {}
    for name, f in (("cat_ms", cat), ("repeat_ms", rep), ("attention_ms", att)):
        row[name] = statistics.median(gpu_ms(f) for _ in range(3))
    row["cache_mb"] = 2 * LAYERS * KVH * n * HD * 2 / 1e6
    res["by_n"][str(n)] = row
    print(n, row, flush=True)
    del k_old, v_old, kk, kr
    torch.cuda.empty_cache()
p = os.path.join(HERE, "..", "runs", "l1_toy_parts.json")
json.dump(res, open(p, "w"), indent=1)
print("saved", p)
