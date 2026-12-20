"""l3_toy.py: static, dynamic and continuous batching on the toy server, with requests arriving over time.
Lesson 3's own run. The toy server is the world's (src/world/toy/: model.py, s3_static_batch.py, s4_continuous.py),
used unchanged: Qwen2.5-0.5B-Instruct in plain PyTorch, bf16, GPU 0. Rough timings.

  cd src/code; KB_SCRATCH=<scratch dir> sh ../../../src/world/gpu.sh inf-l3 <venv>/bin/python l3_toy.py

Requests: prompts from the chat workload (chat template applied), each asking for a length drawn from 16 to 256 tokens
(seeded, end-of-sequence ignored, so lengths are exact), greedy. Three policies, each at most 64 requests per batch:
  static     wait until 64 requests are waiting (or no more will come), run them as one padded batch until its longest
             answer ends (s3_static_batch.generate); nobody joins a running batch.
  dynamic    when the GPU is free and someone waits, wait at most 50 ms for more (or until 64 wait), then run whatever is
             waiting as one padded batch to its longest answer (the same s3 code; only the start rule differs).
  continuous s4_continuous.Engine with 64 slots: every step admits waiting requests into free slots (one prefill each)
             and decodes one token for every running request.
Scenarios:
  arrivals   192 requests arriving at random (Poisson) at 20 per second: first-token time and latency from arrival.
  queue      384 requests all waiting at time 0: the most useful tokens per second each policy gets (static = dynamic
             here, since a full batch is always waiting), with the number and cost of decode steps and of prefills.
3 repeats each, a fresh seed per repeat. Every forward pass is timed (torch.cuda.synchronize after it) and classified:
one new token per row = a decode step, more = a prefill. Writes ../runs/l3_toy.json. About 4 minutes.
"""
import collections, json, os, random, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, os.path.join(WORLD, "toy"))
sys.path.insert(0, WORLD)
import torch
from model import Qwen2, NAME, REV
import s3_static_batch, s4_continuous
import serve_lib as S
from transformers import AutoTokenizer

S.require_lock()
torch.set_num_threads(8)
BMAX, WINDOW, RATE = 64, 0.050, 20.0


class Timed:
    """The toy model with every forward pass timed; the world's code calls it exactly as it calls the model."""
    def __init__(self, m):
        self.m, self.log, self.first = m, [], None

    def __getattr__(self, k):
        return getattr(self.m, k)

    def forward(self, ids, pos, cache=None, mask=None):
        t = time.perf_counter()
        out = self.m.forward(ids, pos, cache, mask)
        torch.cuda.synchronize()
        t1 = time.perf_counter()
        self.log.append(("decode" if ids.shape[1] == 1 else "prefill", ids.shape[0], t1 - t))
        if self.first is None:
            self.first = t1                                   # the batch's prefill is done: its first tokens exist
        return out


m0 = Qwen2(torch.bfloat16)
M = Timed(m0)
tok = AutoTokenizer.from_pretrained(NAME, revision=REV)
chat = [json.loads(l)["prompt"] for l in open(os.path.join(WORLD, "workloads", "chat.jsonl"))]
templ = [tok(tok.apply_chat_template([{"role": "user", "content": c}], add_generation_prompt=True, tokenize=False),
             add_special_tokens=False)["input_ids"] for c in chat]


def workload(n, rate, seed):
    r = random.Random(seed)
    t, reqs = 0.0, []
    for i in range(n):
        if rate:
            t += r.expovariate(rate)
        reqs.append({"i": i, "prompt": templ[r.randrange(len(templ))], "n": r.randint(16, 256), "arrive": t})
    return reqs


def run_batched(reqs, policy):
    """static or dynamic: one padded batch at a time, each run to its longest answer."""
    t0 = time.perf_counter()
    for q in reqs:
        q["t_arrive"] = t0 + q["arrive"]
    pending, done, batches = collections.deque(reqs), [], []
    while pending:
        now = time.perf_counter()
        arrived = [q for q in pending if q["t_arrive"] <= now]
        if not arrived:                                     # nobody waits: sleep until the next arrival
            time.sleep(max(0.0, pending[0]["t_arrive"] - now))
            continue
        if policy == "static":                              # wait for a full batch, unless no more will come
            if len(arrived) < BMAX and len(arrived) < len(pending):
                time.sleep(max(0.0, min(q["t_arrive"] for q in pending if q not in arrived) - now))
                continue
        else:                                               # dynamic: wait at most WINDOW after the oldest arrival
            limit = arrived[0]["t_arrive"] + WINDOW
            if len(arrived) < BMAX and now < limit and len(arrived) < len(pending):
                later = [q["t_arrive"] for q in pending if q not in arrived]
                time.sleep(max(0.0, min([limit] + later) - now))
                continue
        batch = arrived[:BMAX]
        for q in batch:
            pending.remove(q)
        M.first = None
        ts = time.perf_counter()
        outs, st = s3_static_batch.generate(M, [q["prompt"] for q in batch], [q["n"] for q in batch])
        te = time.perf_counter()
        for q, o in zip(batch, outs):
            q["t_first"], q["t_done"], q["out"] = M.first, te, len(o)   # every answer is ready when the batch ends
        batches.append({"size": len(batch), "steps": st["steps"], "slot_waste": st["out_slot_waste"],
                        "prompt_pad_waste": st["prompt_pad_waste"], "s": te - ts})
        done += batch
    return done, {"batches": batches}


def run_continuous(reqs):
    eng = s4_continuous.Engine(M, max_running=BMAX, max_len=1024)
    t0 = time.perf_counter()
    for q in reqs:
        q["t_arrive"] = t0 + q["arrive"]
    pending, live, done, sizes = collections.deque(reqs), [], [], []
    while pending or eng.waiting or eng.running:
        now = time.perf_counter()
        while pending and pending[0]["t_arrive"] <= now:
            q = pending.popleft()
            q["req"] = eng.add(q["prompt"], q["n"])
            live.append(q)
        if not eng.waiting and not eng.running:
            time.sleep(max(0.0, pending[0]["t_arrive"] - now))
            continue
        eng.step()
        sizes.append(eng.last_batch)
        for q in [q for q in live if "t_done" in q["req"]]:
            q["t_first"], q["t_done"], q["out"] = q["req"]["t_first"], q["req"]["t_done"], len(q["req"]["out"])
            live.remove(q)
            done.append(q)
    return done, {"mean_batch": statistics.fmean([s for s in sizes if s]) if any(sizes) else 0}


def measure(policy, reqs):
    M.log = []
    t0 = time.perf_counter()
    done, extra = run_continuous(reqs) if policy == "continuous" else run_batched(reqs, policy)
    t1 = time.perf_counter()
    first_arrival = min(q["t_arrive"] for q in done)
    useful = sum(q["out"] for q in done)
    dec = [x for x in M.log if x[0] == "decode"]
    pre = [x for x in M.log if x[0] == "prefill"]
    res = {"requests": len(done), "useful_tokens": useful, "duration_s": max(q["t_done"] for q in done) - first_arrival,
           "useful_tok_s": useful / (max(q["t_done"] for q in done) - first_arrival),
           "ttft_ms": {"median": statistics.median((q["t_first"] - q["t_arrive"]) * 1e3 for q in done),
                       "p90": sorted((q["t_first"] - q["t_arrive"]) * 1e3 for q in done)[int(0.9 * len(done))]},
           "latency_ms": {"median": statistics.median((q["t_done"] - q["t_arrive"]) * 1e3 for q in done)},
           "decode_steps": len(dec), "decode_s": sum(x[2] for x in dec),
           "decode_step_ms_median": statistics.median(x[2] for x in dec) * 1e3 if dec else None,
           "decode_rows_mean": statistics.fmean(x[1] for x in dec) if dec else None,
           "prefills": len(pre), "prefill_s": sum(x[2] for x in pre),
           "prefill_ms_median": statistics.median(x[2] for x in pre) * 1e3 if pre else None,
           "wall_s": t1 - t0}
    if policy != "continuous":
        b = extra["batches"]
        res["batches"] = len(b)
        res["batch_size_mean"] = statistics.fmean(x["size"] for x in b)
        res["slot_waste"] = 1 - useful / sum(x["size"] * x["steps"] for x in b)
        res["prompt_pad_waste_mean"] = statistics.fmean(x["prompt_pad_waste"] for x in b)
    else:
        res["mean_batch"] = extra["mean_batch"]
    return res


s4_continuous.Engine(M, max_running=8, max_len=1024)        # warm-up: both code paths once
measure("continuous", workload(16, 0, 1))
measure("static", workload(16, 0, 2))
out = {"model": NAME, "revision": REV, "dtype": "bf16", "gpu": torch.cuda.get_device_name(0), "torch": torch.__version__,
       "max_batch": BMAX, "window_ms": WINDOW * 1e3, "rate_req_s": RATE, "runs": {}}
tel = S.Telemetry([0]).__enter__()
for scen, n, rate, policies in (("arrivals", 192, RATE, ("static", "dynamic", "continuous")),
                                ("queue", 384, 0, ("static", "continuous"))):
    out["runs"][scen] = {}
    for pol in policies:
        reps = []
        for rep in range(3):
            tw0 = time.time()
            r = measure(pol, workload(n, rate, 1000 * rep + (7 if scen == "arrivals" else 9)))
            r["telemetry"] = {k: v for k, v in tel.window(tw0, time.time()).items() if not isinstance(v, list)}
            reps.append(r)
            print(scen, pol, rep, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()
                                   if k in ("useful_tok_s", "ttft_ms", "latency_ms", "decode_steps", "prefills",
                                            "prefill_s", "decode_s", "slot_waste", "decode_step_ms_median")}, flush=True)
        out["runs"][scen][pol] = reps
tel.__exit__()
os.makedirs(os.path.join(HERE, "..", "runs"), exist_ok=True)
s = json.dumps({"name": "l3_toy", "environment": S.environment()} | out, indent=1, default=str)
open(os.path.join(HERE, "..", "runs", "l3_toy.json"), "w").write(s.replace(os.path.expanduser("~"), "~"))
print("saved l3_toy.json", len(s) // 1024, "KiB")
