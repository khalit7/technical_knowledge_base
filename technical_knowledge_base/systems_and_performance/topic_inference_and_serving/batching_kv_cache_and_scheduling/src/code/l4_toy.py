"""l4_toy.py: the toy server (Qwen2.5-0.5B-Instruct in plain PyTorch, the course world's src/world/toy/) with its cache
in slots (lesson 3) and in pages (paged_engine.py, this lesson), on GPU 0 in bf16. Rough timings.

  cd src/code; KB_SCRATCH=<scratch dir> sh ../../../src/world/gpu.sh inf-l4 <venv>/bin/python l4_toy.py      (~3 min)

1. Same answers: 16 chat prompts (chat template), greedy, up to 128 new tokens, stop at end-of-sequence; slots (16 slots
   of 1,024 positions) against pages (256 blocks of 64): identical token ids?
2. Same memory, more requests: both caches hold 16,384 token positions (16 slots of 1,024, or 256 blocks of 64). All 256
   chat prompts queued at once, greedy, stop at end-of-sequence or at 1,024 positions in all (prompt plus answer, so
   every request fits a slot). Requests running per step, steps, output tokens per second, first-token wait,
   preemptions. Then pages with a quarter of the memory (64 blocks, 4,096 positions), where the cache runs out and the
   engine preempts.
Writes ../runs/l4_toy.json.
"""
import json, os, statistics, sys, time
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, os.path.join(WORLD, "toy"))
sys.path.insert(0, WORLD)
sys.path.insert(0, HERE)
from model import Qwen2, NAME, REV
import s4_continuous
from paged_engine import PagedEngine
import serve_lib as S
from transformers import AutoTokenizer

S.require_lock()
torch.set_num_threads(8)
EOS = {151645, 151643}
m = Qwen2(torch.bfloat16)
tok = AutoTokenizer.from_pretrained(NAME, revision=REV)
chat = [json.loads(l)["prompt"] for l in open(os.path.join(WORLD, "workloads", "chat.jsonl"))]
prompts = [tok(tok.apply_chat_template([{"role": "user", "content": c}], add_generation_prompt=True, tokenize=False),
              add_special_tokens=False)["input_ids"] for c in chat]
out = {"model": NAME, "revision": REV, "dtype": "bf16", "gpu": torch.cuda.get_device_name(0), "torch": torch.__version__,
       "prompt_tokens": {"n": len(prompts), "median": statistics.median(map(len, prompts)), "max": max(map(len, prompts))}}


def serve(engine, ps, max_new):
    reqs = [engine.add(p, n) for p, n in zip(ps, max_new)]
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    hist = []
    while engine.waiting or engine.running:
        engine.step()
        hist.append(getattr(engine, "last_batch", None) if not hasattr(engine, "running_hist") else engine.running_hist[-1])
    torch.cuda.synchronize()
    dt = time.perf_counter() - t0
    toks = sum(len(r["out"]) for r in reqs)
    return reqs, {"seconds": dt, "steps": len(hist), "out_tokens": toks, "tok_s": toks / dt,
                  "running_mean": statistics.fmean(h for h in hist if h), "running_max": max(hist),
                  "first_token_wait_median_ms": statistics.median((r["t_first"] - t0) * 1e3 for r in reqs),
                  "preemptions": getattr(engine, "preemptions", 0),
                  "requests_preempted": sum(1 for r in reqs if r.get("preempted"))}


# 1. same answers
ps = prompts[:16]
a, ra = serve(s4_continuous.Engine(m, max_running=16, max_len=1024, eos=EOS), ps, [128] * 16)
b, rb = serve(PagedEngine(m, blocks=256, bs=64, eos=EOS), ps, [128] * 16)
same = [x["out"] == y["out"] for x, y in zip(a, b)]
out["same_answers"] = {"requests": 16, "identical": sum(same), "slots": ra, "pages": rb}
print("identical", sum(same), "of 16", flush=True)

# 2. same memory, more requests
max_new = [1024 - len(p) for p in prompts]                  # prompt plus answer fit one 1,024-position slot
runs = {}
for name, make in (("slots_16x1024", lambda: s4_continuous.Engine(m, max_running=16, max_len=1024, eos=EOS)),
                   ("pages_256x64", lambda: PagedEngine(m, blocks=256, bs=64, eos=EOS)),
                   ("pages_64x64", lambda: PagedEngine(m, blocks=64, bs=64, eos=EOS))):
    eng = make()
    reqs, r = serve(eng, prompts, max_new)
    r["cache_bytes"] = eng.cache.bytes()
    r["answer_tokens"] = [len(x["out"]) for x in reqs]
    runs[name] = r
    print(name, {k: v for k, v in r.items() if k != "answer_tokens"}, flush=True)
    del eng
    torch.cuda.empty_cache()
out["same_memory"] = runs
same_ans = sum(x == y for x, y in zip(runs["slots_16x1024"]["answer_tokens"], runs["pages_256x64"]["answer_tokens"]))
out["same_memory_answer_lengths_equal"] = same_ans
os.makedirs(os.path.join(HERE, "..", "runs"), exist_ok=True)
json.dump(out, open(os.path.join(HERE, "..", "runs", "l4_toy.json"), "w"), indent=1)
print("saved l4_toy.json", flush=True)
