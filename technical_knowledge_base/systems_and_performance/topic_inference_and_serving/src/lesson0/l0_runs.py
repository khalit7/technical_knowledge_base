"""l0_runs.py: lesson 0's own runs on the desk (rough timings; GPU 0 of the bench, one RTX 5090). Writes out/l0_runs.json.

  cd src/lesson0 && KB_SCRATCH=~/kb_data/inference/scratch sh ../world/gpu.sh inf-l0 ~/kb_data/inference/venv/bin/python l0_runs.py
  (about 4 minutes: the naive server's model load, then vLLM's start, then a few requests each)

What it measures, on both servers (the naive one first, then the desk), each server started by its pid and stopped by it:
  1. "trace": one real chat request (chat-000 of the chat workload, "How do polar bears stay warm in Arctic winters?"),
     sent as text to /v1/chat/completions, streamed, greedy, max_tokens 512, stopping at the model's end of answer.
     3 repeats (vLLM's prefix cache emptied before each). Kept: the raw server-sent events (first 4 and last 3), the
     answer, the arrival time of every streamed chunk, and the naive server's own timing of each part (x_timing).
  2. "two": two users. User A sends 512 random prompt tokens and asks for 256 (end of answer ignored); user B sends the
     same kind of request 1.0 s later. 3 repeats, each with prompts of its own seed. Kept: each user's send time, first
     token, every token's arrival, end.
Client side, on the CPU: the chat template and tokenizing of the trace prompt, and incremental detokenizing of its answer,
each timed (median of 200 and of 20 runs).
Sampling everywhere: temperature 0, top-p 1, top-k off, repetition penalty 1 (the desk's rule, world/README.md).
"""
import asyncio, json, os, signal, statistics, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "world")
sys.path.insert(0, WORLD)
import serve_lib as S
import aiohttp

OUT = os.path.join(HERE, "out")
NAIVE_PORT = 8021
PROMPT = json.loads(open(os.path.join(WORLD, "workloads", "chat.jsonl")).readline())
SAMPLING = {"temperature": 0.0, "top_p": 1.0, "top_k": -1, "repetition_penalty": 1.0}


async def stream(session, url, body, rec):
    """POST one streaming request; record the send time, every event's arrival time and raw text."""
    rec.update(sent=time.perf_counter(), events=[])   # keeps rec["naive"]
    async with session.post(url, json=body) as resp:
        assert resp.status == 200, await resp.text()
        buf = b""
        async for piece in resp.content.iter_any():
            now = time.perf_counter()
            buf += piece
            while b"\n\n" in buf:
                ev, buf = buf.split(b"\n\n", 1)
                for line in ev.split(b"\n"):
                    if line.startswith(b"data:"):
                        rec["events"].append((now, line[5:].strip().decode()))
    rec["done"] = time.perf_counter()


def parse(rec):
    """Token chunks (vLLM: counted by the per-token log-probabilities it returns; the naive server: one event per token) (events carrying answer text or a token), the answer, server timing if any."""
    t0, chunks, text, x, usage = rec["sent"], [], "", None, None
    for t, d in rec["events"]:
        if d == "[DONE]":
            continue
        j = json.loads(d)
        if "x_timing" in j:
            x = j
            continue
        if j.get("usage"):
            usage = j["usage"]
        ch = (j.get("choices") or [{}])
        if not ch:
            continue
        ch = ch[0]
        c = (ch.get("delta") or {}).get("content")
        if c is None:
            c = ch.get("text")
        lp = ch.get("logprobs") or {}
        n = len(lp.get("content") or lp.get("tokens") or []) if lp else (1 if rec.get("naive") else 0)
        if n:
            chunks.append(((t - t0) * 1e3, n))
            text += c or ""
    out = {"ttft_ms": chunks[0][0] if chunks else None, "e2e_ms": (rec["done"] - t0) * 1e3,
           "chunk_ms": [round(c[0], 3) for c in chunks], "tokens_by_chunk": sum(c[1] for c in chunks), "text": text}
    n = usage["completion_tokens"] if usage else (x["completion_tokens"] if x else out["tokens_by_chunk"])
    out["completion_tokens"] = n
    if usage:
        out["prompt_tokens"] = usage["prompt_tokens"]
    if x:
        out["server"] = x
        out["prompt_tokens"] = x["prompt_tokens"]
    if chunks and n > 1:
        out["tpot_ms"] = (chunks[-1][0] - chunks[0][0]) / (n - 1)
    return out


async def trace(port, chat_url, reset=None, reps=3):
    res = []
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=600)) as s:
        for r in range(reps):
            if reset:
                reset()
            body = {"model": S.MODEL_7B, "messages": [{"role": "user", "content": PROMPT["prompt"]}], "max_tokens": 512,
                    "stream": True, "stream_options": {"include_usage": True}, "logprobs": True} | SAMPLING
            rec = {"naive": reset is None}
            await stream(s, f"http://127.0.0.1:{port}{chat_url}", body, rec)
            p = parse(rec)
            if r == 0:
                ev = [d for _, d in rec["events"]]
                p["raw_first"], p["raw_last"] = ev[:4], ev[-3:]
            else:
                p.pop("text")
            res.append(p)
    return res


async def two(port, reset=None, reps=3, gap_s=1.0):
    res = []
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=600)) as s:
        for r in range(reps):
            if reset:
                reset()
            reqs = S.random_requests(2, 512, 256, seed=S.seed_for("l0", "two", r))
            recs = [{"naive": reset is None}, {"naive": reset is None}]

            async def go(i, delay):
                await asyncio.sleep(delay)
                body = {"model": S.MODEL_7B, "prompt": reqs[i]["prompt_ids"], "max_tokens": 256, "ignore_eos": True,
                        "stream": True, "logprobs": 1} | SAMPLING
                await stream(s, f"http://127.0.0.1:{port}/v1/completions", body, recs[i])

            t0 = time.perf_counter()
            await asyncio.gather(go(0, 0.0), go(1, gap_s))
            rep = {}
            for name, rec in zip("AB", recs):
                p = parse(rec)
                p.pop("text", None)
                p["sent_ms"] = (rec["sent"] - t0) * 1e3
                rep[name] = p
            res.append(rep)
    return res


def naive_phase():
    py = os.path.join(S.VENV, "bin", "python")
    log = os.path.join(S.LOGS, "srv_inf_l0_naive.log")
    os.makedirs(S.LOGS, exist_ok=True)
    env = dict(os.environ, CUDA_DEVICE_ORDER="PCI_BUS_ID", CUDA_VISIBLE_DEVICES="0", OMP_NUM_THREADS="8",
               MKL_NUM_THREADS="8", HF_HUB_OFFLINE="1")
    with open(log, "w") as f:
        proc = subprocess.Popen(["nice", "-n", "15", py, os.path.join(HERE, "naive_server.py"), "--port", str(NAIVE_PORT)],
                                stdout=f, stderr=subprocess.STDOUT, env=env, start_new_session=True)
    t_start = time.time()
    try:
        while time.time() - t_start < 300:                # bounded poll while the model loads
            if proc.poll() is not None:
                raise RuntimeError("naive server exited: " + open(log).read()[-2000:])
            try:
                if urllib.request.urlopen(f"http://127.0.0.1:{NAIVE_PORT}/health", timeout=2).status == 200:
                    break
            except Exception:
                pass
            time.sleep(1)
        else:
            raise RuntimeError("naive server not healthy in 300 s")
        ready = time.time() - t_start
        asyncio.run(trace(NAIVE_PORT, "/v1/chat/completions", reps=1))    # warm-up
        out = {"ready_s": round(ready, 1), "trace": asyncio.run(trace(NAIVE_PORT, "/v1/chat/completions")),
               "two": asyncio.run(two(NAIVE_PORT))}
    finally:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=40)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
    return out


def vllm_phase():
    with S.Server("vllm", S.MODEL_7B, tag="inf_l0", env={"VLLM_SERVER_DEV_MODE": "1"}) as srv:
        S.warmup(srv)
        reset = lambda: S.reset_prefix_cache(srv)
        out = {"trace": asyncio.run(trace(srv.port, "/v1/chat/completions", reset=reset)),
               "two": asyncio.run(two(srv.port, reset=reset))}
    out["server"] = srv.describe()
    return out


def cpu_parts():
    tok = S.tokenizer(S.MODEL_7B)
    msgs = [{"role": "user", "content": PROMPT["prompt"]}]
    t = []
    for _ in range(200):
        a = time.perf_counter()
        text = tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)
        ids = tok(text, add_special_tokens=False)["input_ids"]
        t.append(time.perf_counter() - a)
    return {"template_text": text, "prompt_ids": ids, "prompt_tokens": len(ids),
            "pieces": tok.convert_ids_to_tokens(ids), "template_tokenize_ms_median": statistics.median(t) * 1e3}


def detok_cost(answer):
    tok = S.tokenizer(S.MODEL_7B)
    ids = tok(answer, add_special_tokens=False)["input_ids"]
    per = []
    for _ in range(20):
        sent, a = "", time.perf_counter()
        for i in range(1, len(ids) + 1):
            full = tok.decode(ids[:i])
            if not full.endswith("\ufffd"):
                sent = full
        per.append((time.perf_counter() - a) / len(ids))
    return {"answer_tokens": len(ids), "detok_ms_per_token_median": statistics.median(per) * 1e3,
            "how": "decode all tokens so far and send the new suffix (the naive server's way), per token, mean over the answer"}


if __name__ == "__main__":
    S.require_lock()
    os.makedirs(OUT, exist_ok=True)
    res = {"setup": __doc__.split("\n\n", 1)[1].strip(), "prompt": PROMPT, "environment": S.environment()}
    res["cpu"] = cpu_parts()
    res["naive"] = naive_phase()
    print("naive done", flush=True)
    res["vllm"] = vllm_phase()
    print("vllm done", flush=True)
    res["cpu"]["detok"] = detok_cost(res["vllm"]["trace"][0]["text"])
    s = json.dumps(res, indent=1, default=str).replace(os.path.expanduser("~"), "~")   # no home path in committed files
    open(os.path.join(OUT, "l0_runs.json"), "w").write(s)
    print("wrote", os.path.join(OUT, "l0_runs.json"))
