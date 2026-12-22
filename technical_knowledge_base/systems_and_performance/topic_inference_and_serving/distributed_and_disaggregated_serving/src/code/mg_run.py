"""mg_run.py: lesson 11's serving runs, on the desk (vLLM 0.35.0, bf16, FlashAttention 2, --gpu-memory-utilization 0.9).

  export KB_SCRATCH=~/kb_data/inference/scratch
  sh ../../src/world/gpu.sh inf-l11 ~/kb_data/inference/venv_fast/bin/python -B code/mg_run.py <step> [<step> ...]
Steps (each writes runs/mg_<step>.json; medians of 3 repeats, every repeat its own prompts):
  link     code/mg_link.py: all-reduce and copy times between the cards, no model
  one      the 7B on one card: 1, 16, 64, 256 users (512 in, 256 out), and prompts of 512, 2,048 and 8,192 tokens at 1 user
  tp2      the 7B split over both cards by tensor parallelism: the same
  tp2sock  the same split with NCCL's shared memory switched off (a slower crossing): 1 and 64 users and the prompts
  pp2      the 7B split by pipeline parallelism: the same levels as one
  rep2     two replicas, one per card, users shared evenly between them: 2, 16, 64, 256, 512 users in all
  b14tp2   the 14B, tensor parallel 2, prompts only (its sweep is the world's big14.json)
  b14pp2   the 14B, pipeline parallel 2: 1, 16, 64, 256 users and the prompts
  b14fp8   the 14B in fp8 on one card: 1, 16, 64, 256 users
  pd       16 streaming chats while long documents arrive: two replicas, and a prefill card feeding a decode card (NIXL)
  pdsweep  the prefill/decode pair on the plain sweep: 1, 64, 256 users
"""
import asyncio, json, os, socket, statistics, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE); RUNS = os.path.join(SRC, "runs")
WORLD = os.path.normpath(os.path.join(SRC, "..", "..", "src", "world")); sys.path.insert(0, WORLD)
import serve_lib as S, r_vllm as V
BASE, REP = V.BASE, 3
PROMPTS = (512, 2048, 8192)
L11 = os.path.expanduser("~/kb_data/inference/l11")


def save(name, d):
    d["environment"] = S.environment(); d["date"] = time.strftime("%Y-%m-%d")
    s = json.dumps(d, indent=0).replace(os.path.expanduser("~"), "~")
    open(os.path.join(RUNS, f"mg_{name}.json"), "w").write(s); print("saved", name, len(s), flush=True)


def slim(r):
    r = V.slim(r); r.pop("telemetry", None); return r


def prompts(srv, tag, out):
    """First-token time of one request alone, 8 requests per repeat, 8 tokens out."""
    for n in PROMPTS:
        reps = [slim(S.run_load(srv, S.random_requests(8, n, 8, seed=S.seed_for("l11", tag, "p", n, r)), 1)) for r in range(REP)]
        out[f"prompt{n}"] = {"repeats": reps, "combined": S.combine(reps)}
        print(tag, "prompt", n, out[f"prompt{n}"]["combined"]["ttft_ms.median"], flush=True)


def levels(srv, tag, users, out):
    for c in users:
        reps = [slim(V.sweep_level(srv, c, r, "l11_" + tag)) for r in range(REP)]
        out[f"c{c}"] = {"repeats": reps, "combined": S.combine(reps)}


def served(tag, model, args, gpus, users, do_prompts=True, env=None):
    out = {}
    with S.Server("vllm", model, tag="l11_" + tag, args=BASE + args, gpus=gpus, env=env) as srv:
        S.warmup(srv); levels(srv, tag, users, out)
        if do_prompts:
            prompts(srv, tag, out)
        out["server"] = srv.describe()
    save(tag, out)


# ---- several servers, one client
def drive_many(parts):
    """parts: [(coroutine factory)]; run together, return their results and the window."""
    async def go():
        return await asyncio.gather(*[p() for p in parts])
    t0 = time.perf_counter(); r = asyncio.run(go()); return r, t0, time.perf_counter()


def pair(tag, args=("", ""), envs=({}, {})):
    return [S.Server("vllm", S.MODEL_7B, tag=f"l11_{tag}{g}", args=BASE + list(args[g]), gpus=str(g), port=8011 + g, env=envs[g]) for g in (0, 1)]


def rep2():
    out = {}
    a, b = pair("rep2_", ((), ()))
    with a, b:
        for s in (a, b):
            S.warmup(s)
        for c in (2, 16, 64, 256, 512):
            reps = []
            for r in range(REP):
                q = S.random_requests(max(32, min(2048, 4 * c)), 512, 256, seed=S.seed_for("l11_rep2", c, r)); S.touch_lock()
                m0 = [S.metrics(s.port) for s in (a, b)]
                res, t0, t1 = drive_many([lambda s=s, i=i: S._drive(f"http://127.0.0.1:{s.port}", s.model, q[i::2], c // 2, None, "logprobs", 0.0, 0) for i, s in enumerate((a, b))])
                m1 = [S.metrics(s.port) for s in (a, b)]
                reps.append({"summary": S.summarize(res[0] + res[1], t0, t1), "metrics": S.metrics_diff("vllm", *[{k: x.get(k, 0) + y.get(k, 0) for k in x} for x, y in ((m0[0], m0[1]), (m1[0], m1[1]))]), "gauges": {}})
                print("rep2", c, reps[-1]["summary"]["out_tok_s"], reps[-1]["summary"]["tpot_ms"]["median"], flush=True)
            out[f"c{c}"] = {"repeats": reps, "combined": S.combine(reps)}
        out["server"] = [a.describe(), b.describe()]
    save("rep2", out)


# ---- prefill on card 0, decode on card 1
async def _pd_one(session, p, d, model, req, rec):
    """What a disaggregating router does: ask the prefill server for one token and keep the cache, then hand the decode server
    the same prompt with the address of that cache. Times are the client's; the first token shown is the decode server's."""
    rec["sent"] = time.perf_counter()
    body = {"model": model, "prompt": req["prompt_ids"], "max_tokens": 1, "stream": False, "temperature": 0.0,
            "kv_transfer_params": {"do_remote_decode": True, "do_remote_prefill": False, "remote_engine_id": None, "remote_block_ids": None, "remote_host": None, "remote_port": None}}
    async with session.post(p + "/v1/completions", json=body) as r:
        j = await r.json()
    if "kv_transfer_params" not in j or not j["kv_transfer_params"]:
        rec.update(error="no kv_transfer_params: " + json.dumps(j)[:300], chunks=[]); return
    sent, t_p = rec["sent"], time.perf_counter()

    class Sess:                                   # add the transfer parameters to the harness's own streaming request
        def post(self, url, json=None):
            return session.post(url, json=dict(json, kv_transfer_params=j["kv_transfer_params"]))
    await S._one(Sess(), d + "/v1/completions", model, req, rec, "logprobs", 0.0)
    rec["sent"], rec["prefill_done"] = sent, t_p


async def drive_pd(p, d, model, reqs, users):
    import aiohttp
    recs = [{} for _ in reqs]; sem = asyncio.Semaphore(users)
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0), timeout=aiohttp.ClientTimeout(total=3600)) as s:
        async def go(i):
            async with sem:
                await _pd_one(s, p, d, model, reqs[i], recs[i])
        await asyncio.gather(*[go(i) for i in range(len(reqs))])
    return recs


def pd_pair(tag, extra=()):
    kv = lambda role: json.dumps({"kv_connector": "NixlConnector", "kv_role": role, "kv_buffer_device": "cuda", "kv_load_failure_policy": "fail"})
    env = lambda g: {"PYTHONPATH": os.path.join(L11, "pylib"), "VLLM_NIXL_SIDE_CHANNEL_PORT": str(5600 + 10 * g), "VLLM_SERVER_DEV_MODE": "1"}
    return pair(tag, tuple(list(extra) + ["--kv-transfer-config", kv(r)] for r in ("kv_both", "kv_both")), (env(0), env(1)))


NX = ["vllm:nixl_xfer_time_seconds", "vllm:nixl_post_time_seconds", "vllm:nixl_bytes_transferred"]


def nixl(m0, m1):
    return {k[5:]: {"sum": m1.get(k + "_sum", 0) - m0.get(k + "_sum", 0), "count": m1.get(k + "_count", 0) - m0.get(k + "_count", 0)} for k in NX}


def summ(recs, t0, t1, keep=0):
    d = {"summary": S.summarize(recs, t0, t1)}
    if keep:
        d["requests"] = [{"sent_ms": round((r["sent"] - t0) * 1e3, 2), "chunks_ms": [round((t - t0) * 1e3, 2) for t, _ in r["chunks"]]} for r in recs[:keep]]
    ph = [r["prefill_done"] - r["sent"] for r in recs if "prefill_done" in r]
    if ph:
        d["prefill_ms"] = S.stats(ph)
    return d


def pd():
    chats = S.text_requests(os.path.join(WORLD, "workloads", "chat.jsonl"), out_len=1024, ignore_eos=True)
    docs = S.text_requests(os.path.join(WORLD, "workloads", "long_document.jsonl"), out_len=8, ignore_eos=True)
    out = {"setup": "16 users streaming chat answers (chat workload, 1,024 tokens each, 32 requests) while 4 long documents (12,000 tokens + request, 8 out) arrive one after another from 5 s in; every repeat starts with cold prefix caches"}

    async def late(co):
        await asyncio.sleep(5); return await co()
    U = lambda s: f"http://127.0.0.1:{s.port}"
    for mode in ("rep2", "pd"):
        a, b = pd_pair("pd_", ("--max-model-len", "16384")) if mode == "pd" else pair("pdrep_", (("--max-model-len", "16384"),) * 2, ({"VLLM_SERVER_DEV_MODE": "1"},) * 2)
        reps = []
        with a, b:
            S.warmup(a); S.warmup(b)
            if mode == "pd":                       # the first hand-over also sets up the connection: leave it out
                asyncio.run(drive_pd(U(a), U(b), a.model, S.random_requests(4, 600, 8, seed=S.seed_for("l11", "pdwarm")), 1))
            for r in range(REP):
                S.reset_prefix_cache(a); S.reset_prefix_cache(b); S.touch_lock()
                k = (r * 32) % (len(chats) - 32); q, dq = chats[k:k + 32], docs[r % 2 * 4: r % 2 * 4 + 4]
                m0 = S.metrics(b.port)
                if mode == "rep2":                 # each card: half the chats and every other document
                    D = lambda s, x, u: (lambda: S._drive(U(s), s.model, x, u, None, "logprobs", 0.0, 0))
                    async def alt():
                        o = []
                        for i, x in enumerate(dq):
                            o += await S._drive(U((a, b)[i % 2]), a.model, [x], 1, None, "logprobs", 0.0, 0)
                        return o
                    (c0, c1, dd), t0, t1 = drive_many([D(a, q[0::2], 8), D(b, q[1::2], 8), lambda: late(alt)])
                    ch = c0 + c1
                else:
                    (ch, dd), t0, t1 = drive_many([lambda: drive_pd(U(a), U(b), a.model, q, 16), lambda: late(lambda: drive_pd(U(a), U(b), a.model, dq, 1))])
                # chunk times are kept for the 16 chats of the first wave (the documents arrive during it), repeat 0
                first = sorted(range(len(ch)), key=lambda i: ch[i]["sent"])[:16] if r == 0 else []
                ch = [ch[i] for i in first] + [c for i, c in enumerate(ch) if i not in first]
                x = {"chat": summ(ch, t0, t1, 16 if r == 0 else 0), "docs": summ(dd, t0, t1, 4), "nixl": nixl(m0, S.metrics(b.port))}
                reps.append(x); c, d = x["chat"]["summary"], x["docs"]["summary"]
                print(mode, r, "chat gap med/p99/max", *[round(c["itl_ms"][z], 1) for z in ("median", "p99", "max")], "ttft", round(c["ttft_ms"]["median"], 1), "tpot", round(c["tpot_ms"]["median"], 2), "| doc ttft", round(d["ttft_ms"]["median"], 1), c["errors"], d["errors"], x["nixl"], flush=True)
        out[mode] = {"repeats": reps, "server": [a.describe(), b.describe()]}
    save("pd", out)


def pdsweep():
    out = {}
    a, b = pd_pair("pdsweep_")
    U = lambda s: f"http://127.0.0.1:{s.port}"
    with a, b:
        S.warmup(a); S.warmup(b)
        asyncio.run(drive_pd(U(a), U(b), a.model, S.random_requests(4, 600, 8, seed=S.seed_for("l11", "pdwarm")), 1))
        for c in (1, 64, 256):
            reps = []
            for r in range(REP):
                q = S.random_requests(V.n_for(c), 512, 256, seed=S.seed_for("l11_pdsweep", c, r)); S.touch_lock(); m0 = S.metrics(b.port)
                (recs,), t0, t1 = drive_many([lambda: drive_pd(U(a), U(b), a.model, q, c)])
                reps.append({**summ(recs, t0, t1), "metrics": {}, "gauges": {}, "nixl": nixl(m0, S.metrics(b.port))})
                s = reps[-1]["summary"]; print("pdsweep", c, s["out_tok_s"], s["tpot_ms"]["median"], s["ttft_ms"]["median"], s["errors"], reps[-1]["nixl"], flush=True)
            out[f"c{c}"] = {"repeats": reps, "combined": S.combine(reps)}
        out["server"] = [a.describe(), b.describe()]
    save("pdsweep", out)


LV = (1, 16, 64, 256)
STEPS = {
    "link": lambda: subprocess.run([sys.executable, "-B", os.path.join(HERE, "mg_link.py"), os.path.join(RUNS, "mg_link.json")], check=True, env=S.engine_env(S.vllm_venv(), "0,1"), timeout=600),
    "one": lambda: served("one", S.MODEL_7B, [], "0", LV),
    "tp2": lambda: served("tp2", S.MODEL_7B, ["--tensor-parallel-size", "2"], "0,1", LV),
    "tp2sock": lambda: served("tp2sock", S.MODEL_7B, ["--tensor-parallel-size", "2"], "0,1", (1, 64), env={"NCCL_SHM_DISABLE": "1"}),
    "pp2": lambda: served("pp2", S.MODEL_7B, ["--pipeline-parallel-size", "2"], "0,1", LV),
    "rep2": rep2,
    "b14tp2": lambda: served("b14tp2", S.MODEL_14B, ["--tensor-parallel-size", "2"], "0,1", (1,)),
    "b14pp2": lambda: served("b14pp2", S.MODEL_14B, ["--pipeline-parallel-size", "2"], "0,1", LV),
    "b14fp8": lambda: served("b14fp8", S.MODEL_14B, ["--quantization", "fp8"], "0", LV),
    "pd": pd, "pdsweep": pdsweep}

def ports_free(ports=(8011, 8012, 5600, 5610)):
    """Refuse to start when something already answers on a port of ours: its traffic, or ours, would reach the wrong server."""
    for p in ports:
        with socket.socket() as k:
            k.settimeout(1)
            if k.connect_ex(("127.0.0.1", p)) == 0:
                raise RuntimeError(f"port {p} already answers: not ours, so nothing is started")


if __name__ == "__main__":
    S.require_lock(); bad = []
    for s in sys.argv[1:]:
        t = time.time(); print(f"=== {s} {time.strftime('%H:%M:%S')}", flush=True)
        try:
            ports_free(); STEPS[s]()
        except Exception as e:                     # one failing step must not cost the others: record it and go on
            import traceback; traceback.print_exc(); bad.append(s); print("FAILED", s, repr(e)[-1500:], flush=True)
        print(f"=== {s} done in {time.time() - t:.0f} s", flush=True); time.sleep(3)
    print("ALL DONE; failed:", bad, flush=True)
