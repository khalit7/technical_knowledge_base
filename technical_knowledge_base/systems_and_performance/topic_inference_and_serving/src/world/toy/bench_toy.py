"""bench_toy.py: the toy server's four stages timed on the bench (GPU 0, bf16, Qwen2.5-0.5B-Instruct). Rough timings.

  sh ../gpu.sh inf-world ~/kb_data/inference/venv/bin/python bench_toy.py        (about 4 minutes)

1. One request, 512 random prompt tokens, 256 new tokens: the time of every decode step, without a cache (stage i:
   each step re-runs the whole sequence) and with one (stage ii). Three repeats; medians.
2. Users: 1, 8 and 64 users, each sending 3 requests one after another (a user sends the next as soon as the last
   answer is complete: a closed loop). Prompts: the chat workload with the chat template; each request asks for a
   seeded random length of 16 to 256 tokens (end-of-sequence ignored, so lengths are exact). Served three ways:
     ii   one request at a time (first come, first served)
     iii  static batches: whatever is waiting (up to the number of users) runs as one padded batch to its longest answer
     iv   continuous batching with as many slots as users
   Reported: useful output tokens per second, first-token time and request latency (median), wasted batch slots (iii),
   and the decode step's time against the number of running requests (iv). Writes ../runs/toy_bench.json.
"""
import collections, json, os, random, statistics, sys, time
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from model import Qwen2, NAME, REV
from kv_cache import GrowingCache
import s1_no_cache, s2_kv_cache, s3_static_batch, s4_continuous
import serve_lib as S
from transformers import AutoTokenizer

S.require_lock()
torch.set_num_threads(8)
m = Qwen2(torch.bfloat16)
tok = AutoTokenizer.from_pretrained(NAME, revision=REV)
out = {"model": NAME, "revision": REV, "dtype": "bf16", "gpu": torch.cuda.get_device_name(0), "torch": torch.__version__}
tel = S.Telemetry([int(os.environ.get("CUDA_VISIBLE_DEVICES", "0").split(",")[0])]).__enter__()


def timed_steps(stage, prompt, n):
    """Decode step times (ms) for one request: stage 'i' (no cache) or 'ii' (KV cache)."""
    dev, ids, times = m.device, list(prompt), []
    cache = GrowingCache(m.layers) if stage == "ii" else None
    torch.cuda.synchronize()
    t = time.perf_counter()
    logits = m.forward(torch.tensor([ids], device=dev), torch.arange(len(ids), device=dev)[None], cache)
    nxt = int(logits[0].argmax())
    prefill = time.perf_counter() - t
    for step in range(n - 1):
        ids.append(nxt)
        t = time.perf_counter()
        if cache is None:
            logits = m.forward(torch.tensor([ids], device=dev), torch.arange(len(ids), device=dev)[None])
        else:
            logits = m.forward(torch.tensor([[nxt]], device=dev), torch.tensor([[len(ids) - 1]], device=dev), cache)
        nxt = int(logits[0].argmax())                      # int() waits for the GPU: the step is complete
        times.append((time.perf_counter() - t) * 1e3)
    return prefill * 1e3, times


rng = random.Random(7)
prompt = [rng.randrange(1000, 100000) for _ in range(512)]
timed_steps("ii", prompt[:64], 16)                         # warm-up
t0w = time.time()
rows = {}
for stage in ("i", "ii"):
    reps = [timed_steps(stage, prompt, 256) for _ in range(3)]
    per_step = [statistics.median(r[1][k] for r in reps) for k in range(255)]
    rows[stage] = {"prefill_ms": statistics.median(r[0] for r in reps),
                   "step_ms_at": {str(k + 2): round(per_step[k], 3) for k in (0, 63, 127, 254)},  # token number -> ms
                   "mean_step_ms": statistics.fmean(per_step),
                   "spread_mean_step": (max(statistics.fmean(r[1]) for r in reps) - min(statistics.fmean(r[1]) for r in reps))
                                       / statistics.fmean(per_step)}
    print(stage, rows[stage], flush=True)
out["one_request"] = {"prompt_tokens": 512, "new_tokens": 256, "repeats": 3, "stages": rows,
                      "telemetry": tel.window(t0w, time.time())}

chat = [json.loads(l)["prompt"] for l in open(os.path.join(S.HERE, "workloads", "chat.jsonl"))]
templ = [tok(tok.apply_chat_template([{"role": "user", "content": c}], add_generation_prompt=True, tokenize=False),
             add_special_tokens=False)["input_ids"] for c in chat]


def workload(users, per_user=3, seed=11):
    r = random.Random(seed * 1000 + users)
    return {u: [(templ[(u * per_user + k) % len(templ)], r.randint(16, 256)) for k in range(per_user)] for u in range(users)}


def serve(kind, users):
    wl, q, done, recs = workload(users), collections.deque(), {}, []
    t0 = time.perf_counter()

    def submit(u, k):
        p, n = wl[u][k]
        q.append({"user": u, "k": k, "prompt": p, "n": n, "t_submit": time.perf_counter()})

    def finish(rec):
        rec["t_done"] = time.perf_counter()
        recs.append(rec)
        if rec["k"] + 1 < len(wl[rec["user"]]):
            submit(rec["user"], rec["k"] + 1)
    for u in wl:
        submit(u, 0)
    stats = {"computed_slots": 0, "useful": 0, "steps": []}
    if kind == "ii":
        while q:
            rec = q.popleft()
            first = []
            out_ = s2_kv_cache.generate(m, rec["prompt"], rec["n"], on_token=lambda t: first or first.append(time.perf_counter()))
            rec["t_first"], rec["out"] = first[0], len(out_)
            finish(rec)
    elif kind == "iii":
        while q:
            batch = [q.popleft() for _ in range(min(len(q), users))]
            outs, st = s3_static_batch.generate(m, [r["prompt"] for r in batch], [r["n"] for r in batch])
            stats["computed_slots"] += st["computed_out_slots"]
            stats["useful"] += st["useful_out_tokens"]
            for r, o in zip(batch, outs):
                r["t_first"], r["out"] = time.perf_counter(), len(o)   # a static batch returns everything at its end
                finish(r)
    else:
        eng = s4_continuous.Engine(m, max_running=users, max_len=1024)
        live = []
        while q or eng.waiting or eng.running:
            while q:
                rec = q.popleft()
                rec["req"] = eng.add(rec["prompt"], rec["n"])
                rec["req"]["t_arrive"] = rec["t_submit"]
                live.append(rec)
            ts = time.perf_counter()
            running = eng.step()
            stats["steps"].append((eng.last_batch, (time.perf_counter() - ts) * 1e3))   # admits included: rough
            for rec in [r for r in live if "t_done" in r["req"]]:
                rec["t_first"], rec["out"] = rec["req"]["t_first"], len(rec["req"]["out"])
                live.remove(rec)
                finish(rec)
    t1 = time.perf_counter()
    useful = sum(r["out"] for r in recs)
    res = {"requests": len(recs), "useful_tokens": useful, "duration_s": t1 - t0, "useful_tok_s": useful / (t1 - t0),
           "ttft_ms_median": statistics.median((r["t_first"] - r["t_submit"]) * 1e3 for r in recs),
           "latency_ms_median": statistics.median((r["t_done"] - r["t_submit"]) * 1e3 for r in recs)}
    if kind == "iii":
        res["wasted_slot_share"] = 1 - stats["useful"] / stats["computed_slots"]
    if kind == "iv":
        by = collections.defaultdict(list)
        for n, ms in stats["steps"]:
            by[n].append(ms)
        res["step_ms_by_batch"] = {str(n): round(statistics.median(v), 3) for n, v in sorted(by.items()) if len(v) >= 5}
    return res


serve("iv", 8)                                             # warm-up of the batched path
users_rows = {}
for users in (1, 8, 64):
    users_rows[str(users)] = {}
    for kind in ("ii", "iii", "iv"):
        t0w = time.time()
        reps = [serve(kind, users) for _ in range(3 if users < 64 or kind != "ii" else 1)]
        med = {k: statistics.median(r[k] for r in reps) for k in reps[0] if isinstance(reps[0][k], (int, float))}
        med["spread_useful_tok_s"] = (max(r["useful_tok_s"] for r in reps) - min(r["useful_tok_s"] for r in reps)) / med["useful_tok_s"]
        med["repeats"] = len(reps)
        if kind == "iv":
            med["step_ms_by_batch"] = reps[-1]["step_ms_by_batch"]
        med["telemetry"] = tel.window(t0w, time.time())
        users_rows[str(users)][kind] = med
        print(users, kind, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in med.items() if k != "telemetry"}, flush=True)
out["users"] = {"requests_per_user": 3, "out_len": "uniform 16..256, seeded, eos ignored", "prompts": "workloads/chat.jsonl, chat template",
                "runs": users_rows}
tel.__exit__()
S.save("toy_bench", out)
