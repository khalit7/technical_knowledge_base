"""l4_toy_control.py: the control for l4_toy.py's changed answers. All 256 chat prompts, greedy, up to 1,024 positions,
on the toy (Qwen2.5-0.5B-Instruct, bf16, GPU 0): slots (16 of 1,024) against pages limited to 16 running requests
(256 blocks of 64, max_running=16: it cannot run out of blocks, so it never preempts, and it admits in the same order),
then pages unlimited (256 blocks): which answers differ from the slots' token for token, and were those requests preempted?

  cd src/code; KB_SCRATCH=<scratch dir> sh ../../../src/world/gpu.sh inf-l4 <venv>/bin/python l4_toy_control.py
Writes ../runs/l4_toy_control.json.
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


max_new = [1024 - len(p) for p in prompts]
res = {}
outs = {}
for name, make in (("slots_16x1024", lambda: s4_continuous.Engine(m, max_running=16, max_len=1024, eos=EOS)),
                   ("pages_256x64_max16", lambda: PagedEngine(m, blocks=256, bs=64, max_running=16, eos=EOS)),
                   ("pages_256x64", lambda: PagedEngine(m, blocks=256, bs=64, eos=EOS))):
    eng = make()
    reqs = [eng.add(p, n) for p, n in zip(prompts, max_new)]
    while eng.waiting or eng.running:
        eng.step()
    outs[name] = [r["out"] for r in reqs]
    res[name] = {"preemptions": getattr(eng, "preemptions", 0), "preempted": [i for i, r in enumerate(reqs) if r.get("preempted")]}
    print(name, res[name]["preemptions"], flush=True)
    del eng
    torch.cuda.empty_cache()
base = outs["slots_16x1024"]
for name in ("pages_256x64_max16", "pages_256x64"):
    diff = [i for i, (x, y) in enumerate(zip(base, outs[name])) if x != y]
    pre = set(res[name]["preempted"])
    res[name].update({"identical": 256 - len(diff), "differ": len(diff), "differ_and_preempted": len([i for i in diff if i in pre]),
                      "differ_not_preempted": len([i for i in diff if i not in pre]), "preempted_count": len(pre)})
    res[name].pop("preempted")
    print(name, {k: v for k, v in res[name].items()}, flush=True)
out["control"] = res
json.dump(out, open(os.path.join(HERE, "..", "runs", "l4_toy_control.json"), "w"), indent=1)
print("saved l4_toy_control.json", flush=True)
