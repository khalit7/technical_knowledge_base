"""l2_runs.py: lesson 2's own runs on the desk (vLLM 0.35.0, Qwen2.5-7B-Instruct, bf16, GPU 0, FlashAttention 2,
vLLM's default backend here; the world's harness serve_lib.py for starting and stopping servers, unchanged).
Timings rough.

  cd src/code; KB_SCRATCH=<scratch dir> sh ../../../src/world/gpu.sh inf-l2 <venv_fast>/bin/python l2_runs.py desk det detbi hf

Steps (each writes ../runs/l2_<step>.json):
  desk   One desk server (the world's flags: --gpu-memory-utilization 0.9, --generation-config vllm; prefix cache on):
         polar:  the polar-bear question (lesson 0), greedy, 512 tokens at most, the top 20 log-probabilities and the
                 token id of every answer token;
         seeds:  the same question at temperature 0.7, top-p 0.8, top-k 20 (Qwen's generation_config values), 40 tokens,
                 three times with seed 1234 and three times with no seed;
         stops:  the same question with max_tokens 30; with stop ["Arctic"]; with stop_token_ids [the id of " fur"];
         cost:   what the sampler costs: 512 random prompt tokens, 256 out (end ignored), 1 user (8 requests) and 64 users
                 (128 requests), four settings: greedy; T 0.7 top-p 0.8 top-k 20; the same plus repetition penalty 1.05
                 (Qwen's full generation_config); T 1 min-p 0.1. 3 repeats each, fresh prompts every time;
         json:   structured output: an extraction prompt without and with a JSON schema (the outputs and token ids);
                 then the cost of the grammar: chat-workload prompts asking for an answer, greedy, 256 tokens at most,
                 without a schema and with {"answer": string} (vLLM's "auto" backend), 1 user (8 requests) and 64 users
                 (128 requests), 3 repeats; the first request with a new schema timed apart (grammar compile).
  det    Determinism: a server with the prefix cache OFF (so every prompt is recomputed). 16 chat-workload prompts,
         greedy, 256 tokens at most, sent (a) one at a time, twice; (b) all 16 at once; (c) among 48 other chat prompts,
         64 at once, twice. Every answer's token ids and its top-2 log-probabilities at every position.
  detbi  The same as det with VLLM_BATCH_INVARIANT=1 (vLLM's batch-invariant mode), plus time per output token at 1 and
         64 users, if the server starts on this card; if not, the error is recorded.
  hf     The 7B's full logits (all 152,064 rows) at every position of the desk's polar-bear answer, through Hugging Face
         transformers on GPU 0 (the same weights and revision; not the desk's engine): kept as a float32 array outside the repo
         (~/kb_data/inference/l2/polar_logits.npy; l2_exact.py turns it into the counts the lesson quotes); and a matmul
         check: one row multiplied alone and inside a batch of 64 rows, in bf16 on the GPU.
"""
import asyncio, json, os, random, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S

OUT = os.path.join(HERE, "..", "runs")
M = S.MODEL_7B
BASE = ["--gpu-memory-utilization", "0.9"]
REPEATS = 3
CHAT = os.path.join(WORLD, "workloads", "chat.jsonl")
POLAR = "How do polar bears stay warm in Arctic winters?"


def save(name, data):
    os.makedirs(OUT, exist_ok=True)
    data = {"name": name, "environment": S.environment()} | data
    s = json.dumps(data, indent=1, default=str, ensure_ascii=False)
    s = s.replace(os.path.expanduser("~"), "~")
    if len(s) > 900_000:
        raise ValueError(f"{name}: {len(s)} bytes, over the 1 MB rule")
    p = os.path.join(OUT, name + ".json")
    open(p, "w").write(s)
    print("saved", p, len(s) // 1024, "KiB", flush=True)


def describe(srv):
    return json.loads(json.dumps(srv.describe(), default=str).replace(os.path.expanduser("~"), "~"))


def chat_ids(text, system=None):
    tok = S.tokenizer(M)
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": text}]
    return tok(tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False), add_special_tokens=False)["input_ids"]


# ------------------------------------------------------------------ a small client: any sampling knobs, token ids kept
NEUTRAL = {"temperature": 0.0, "top_p": 1.0, "top_k": -1, "repetition_penalty": 1.0}


async def _one(session, base, body, rec):
    rec.update(sent=time.perf_counter(), chunks=[], ids=[], lps=[], text="", finish=None, stop_reason=None, error=None)
    body = dict(body, stream=True, return_token_ids=True)
    try:
        async with session.post(base + "/v1/completions", json=body) as resp:
            if resp.status != 200:
                rec["error"] = f"HTTP {resp.status}: {(await resp.text())[:400]}"
                return
            buf = b""
            async for piece in resp.content.iter_any():
                now = time.perf_counter()
                buf += piece
                while b"\n\n" in buf:
                    ev, buf = buf.split(b"\n\n", 1)
                    for line in ev.split(b"\n"):
                        if not line.startswith(b"data:"):
                            continue
                        data = line[5:].strip()
                        if data == b"[DONE]":
                            continue
                        j = json.loads(data)
                        for ch in j.get("choices") or []:
                            ids = ch.get("token_ids") or []
                            if ids:
                                rec["chunks"].append((now, len(ids)))
                                rec["ids"] += ids
                            lp = ch.get("logprobs") or {}
                            if lp.get("top_logprobs"):
                                rec["lps"] += lp["top_logprobs"]
                            rec["text"] += ch.get("text") or ""
                            if ch.get("finish_reason"):
                                rec["finish"] = ch["finish_reason"]
                                rec["stop_reason"] = ch.get("stop_reason")
    except Exception as e:  # noqa: BLE001
        rec["error"] = repr(e)[:300]
    rec["done"] = time.perf_counter()


async def _drive(base, bodies, users):
    import aiohttp
    recs = [{} for _ in bodies]
    sem = asyncio.Semaphore(users)
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0),
                                     timeout=aiohttp.ClientTimeout(total=3600, sock_read=600)) as s:
        async def go(i, b):
            async with sem:
                await _one(s, base, b, recs[i])
        await asyncio.gather(*[go(i, b) for i, b in enumerate(bodies)])
    return recs


def send(srv, bodies, users):
    S.touch_lock()
    t0 = time.perf_counter()
    recs = asyncio.run(_drive(f"http://127.0.0.1:{srv.port}", [dict(model=M) | b for b in bodies], users))
    t1 = time.perf_counter()
    S.touch_lock()
    return recs, t0, t1


def summary(recs, t0, t1):
    ok = [r for r in recs if not r["error"] and r["chunks"]]
    tpot = [(r["chunks"][-1][0] - r["chunks"][0][0]) / (len(r["ids"]) - r["chunks"][0][1]) * 1e3 for r in ok
            if len(r["ids"]) - r["chunks"][0][1] > 0]
    ttft = [(r["chunks"][0][0] - r["sent"]) * 1e3 for r in ok]
    out = sum(len(r["ids"]) for r in ok)
    return {"requests": len(recs), "completed": len(ok), "errors": [r["error"] for r in recs if r["error"]][:3],
            "out_tokens": out, "out_tok_s": out / (t1 - t0), "tpot_ms_median": statistics.median(tpot) if tpot else None,
            "ttft_ms_median": statistics.median(ttft) if ttft else None,
            "out_len_mean": out / len(ok) if ok else None}


def random_bodies(n, seed, extra, prompt_len=512, out_len=256):
    rng = random.Random(seed)
    return [dict(NEUTRAL, prompt=[rng.randrange(1000, 100000) for _ in range(prompt_len)], max_tokens=out_len,
                 ignore_eos=True, logprobs=1) | extra for _ in range(n)]


def chat_rows(n, start=0):
    rows = [json.loads(l) for l in open(CHAT)]
    return rows[start:start + n]


# ------------------------------------------------------------------ step desk
SAMPLER_SETTINGS = {
    "greedy": {},
    "qwen_no_penalty": {"temperature": 0.7, "top_p": 0.8, "top_k": 20},
    "qwen_full": {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "repetition_penalty": 1.05},
    "min_p": {"temperature": 1.0, "min_p": 0.1},
}
EXTRACT = ('Extract the person in this sentence as JSON with the fields "name" (a string) and "age" (an integer): '
           '"Maria Lopez, who turned 34 last spring, runs the bakery on Elm Street."')
SCHEMA_PERSON = {"type": "object", "properties": {"name": {"type": "string"}, "age": {"type": "integer"}},
                 "required": ["name", "age"], "additionalProperties": False}
SCHEMA_ANSWER = {"type": "object", "properties": {"answer": {"type": "string"}}, "required": ["answer"],
                 "additionalProperties": False}


def step_desk():
    tok = S.tokenizer(M)
    out = {}
    with S.Server("vllm", M, tag="l2_desk", args=BASE) as srv:
        S.warmup(srv)
        out["server"] = describe(srv)
        pid = chat_ids(POLAR)
        # polar: the greedy answer with its top-20 log-probabilities
        recs, _, _ = send(srv, [dict(NEUTRAL, prompt=pid, max_tokens=512, logprobs=20)], 1)
        r = recs[0]
        out["polar"] = {"prompt_ids": pid, "ids": r["ids"], "text": r["text"], "finish": r["finish"],
                        "top20": r["lps"], "error": r["error"]}
        print("polar", len(r["ids"]), r["finish"], r["error"], flush=True)
        # seeds
        qwen = {"temperature": 0.7, "top_p": 0.8, "top_k": 20}
        seeds = {}
        for label, extra in (("seed1234", {"seed": 1234}), ("noseed", {})):
            texts = []
            for _ in range(3):
                recs, _, _ = send(srv, [dict(NEUTRAL, prompt=pid, max_tokens=40) | qwen | extra], 1)
                texts.append({"ids": recs[0]["ids"], "text": recs[0]["text"]})
            seeds[label] = texts
        out["seeds"] = seeds
        # stops
        fur = tok.encode(" fur", add_special_tokens=False)
        stops = {}
        for label, extra in (("max30", {"max_tokens": 30}), ("stop_arctic", {"max_tokens": 512, "stop": ["Arctic"]}),
                             ("stop_fur_id", {"max_tokens": 512, "stop_token_ids": fur}),
                             ("stop_arctic_incl", {"max_tokens": 512, "stop": ["Arctic"], "include_stop_str_in_output": True})):
            recs, _, _ = send(srv, [dict(NEUTRAL, prompt=pid) | extra], 1)
            stops[label] = {"extra": extra, "ids": recs[0]["ids"], "text": recs[0]["text"], "finish": recs[0]["finish"],
                            "stop_reason": recs[0]["stop_reason"], "error": recs[0]["error"]}
            print("stop", label, recs[0]["finish"], recs[0]["stop_reason"], len(recs[0]["ids"]), flush=True)
        out["stops"] = stops
        # cost of the sampler settings
        cost = {}
        for name, extra in SAMPLER_SETTINGS.items():
            cost[name] = {}
            for users, n in ((1, 8), (64, 128)):
                reps = []
                for rep in range(REPEATS):
                    bodies = random_bodies(n, S.seed_for("l2_cost", name, users, rep), extra)
                    recs, t0, t1 = send(srv, bodies, users)
                    reps.append(summary(recs, t0, t1))
                    print("cost", name, users, rep, round(reps[-1]["tpot_ms_median"], 3), reps[-1]["errors"], flush=True)
                cost[name][f"c{users}"] = {"reps": reps,
                                           "tpot_ms": S.med_spread([x["tpot_ms_median"] for x in reps]),
                                           "out_tok_s": S.med_spread([x["out_tok_s"] for x in reps])}
        out["cost"] = cost
        # structured output: the extraction prompt without and with the schema
        eid = chat_ids(EXTRACT)
        js = {}
        for label, extra in (("free", {}), ("schema", {"structured_outputs": {"json": SCHEMA_PERSON}})):
            recs, _, _ = send(srv, [dict(NEUTRAL, prompt=eid, max_tokens=120, logprobs=20) | extra], 1)
            js[label] = {"ids": recs[0]["ids"], "text": recs[0]["text"], "top20": recs[0]["lps"],
                         "finish": recs[0]["finish"], "error": recs[0]["error"]}
            print("json", label, repr(recs[0]["text"][:120]), recs[0]["error"], flush=True)
        out["extract"] = {"prompt": EXTRACT, "prompt_ids": eid, "schema": SCHEMA_PERSON, "runs": js}
        # compile time: a schema the server has not seen, then the same schema again (one request each, 3 new schemas)
        compile_t = []
        for k in range(3):
            sch = {"type": "object", "properties": {f"field_{k}_{j}": {"type": "string"} for j in range(4)},
                   "required": [f"field_{k}_0"], "additionalProperties": False}
            b = dict(NEUTRAL, prompt=chat_ids(f"Fill in a small record number {k} as JSON."), max_tokens=24, logprobs=1,
                     structured_outputs={"json": sch})
            first, _, _ = send(srv, [b], 1)
            again, _, _ = send(srv, [b], 1)
            compile_t.append({"first_ttft_ms": (first[0]["chunks"][0][0] - first[0]["sent"]) * 1e3,
                              "again_ttft_ms": (again[0]["chunks"][0][0] - again[0]["sent"]) * 1e3})
            print("compile", compile_t[-1], flush=True)
        out["compile"] = compile_t
        # cost of the grammar on chat prompts
        rows = chat_rows(128, start=0)
        gram = {}
        for name, extra in (("free", {}), ("schema", {"structured_outputs": {"json": SCHEMA_ANSWER}})):
            gram[name] = {}
            for users, n in ((1, 8), (64, 128)):
                reps = []
                for rep in range(REPEATS):
                    start = (rep * 7) % 120
                    sel = (rows[start:] + rows[:start])[:n]
                    bodies = [dict(NEUTRAL, prompt=chat_ids(x["prompt"] + " Answer in JSON with one field, \"answer\"."),
                                   max_tokens=256, logprobs=1) | extra for x in sel]
                    recs, t0, t1 = send(srv, bodies, users)
                    reps.append(summary(recs, t0, t1))
                    print("gram", name, users, rep, reps[-1]["tpot_ms_median"], reps[-1]["out_len_mean"], reps[-1]["errors"], flush=True)
                gram[name][f"c{users}"] = {"reps": reps, "tpot_ms": S.med_spread([x["tpot_ms_median"] for x in reps]),
                                           "out_tok_s": S.med_spread([x["out_tok_s"] for x in reps]),
                                           "out_len_mean": S.med_spread([x["out_len_mean"] for x in reps])}
        out["grammar_cost"] = gram
        out["server_after"] = describe(srv)
    save("l2_desk", out)


# ------------------------------------------------------------------ steps det and detbi
def det_runs(srv):
    rows = chat_rows(64, start=0)
    probe = rows[:16]
    def bodies(rs):
        return [dict(NEUTRAL, prompt=chat_ids(x["prompt"]), max_tokens=256, logprobs=2) for x in rs]
    res = {}
    for label, rs, users in (("alone_1", probe, 1), ("alone_2", probe, 1), ("together16", probe, 16),
                             ("batch64_1", rows, 64), ("batch64_2", rows, 64)):
        recs, t0, t1 = send(srv, bodies(rs), users)
        res[label] = {"users": users, "summary": summary(recs, t0, t1),
                      "answers": [{"id": x["id"], "ids": r["ids"],
                                   "top2": [[round(v, 4) for v in sorted(d.values(), reverse=True)[:2]] for d in r["lps"]],
                                   "finish": r["finish"]} for x, r in zip(rs[:16], recs[:16])]}
        print("det", label, res[label]["summary"]["tpot_ms_median"], res[label]["summary"]["errors"], flush=True)
    return res


def compare(res):
    ref = res["alone_1"]["answers"]
    cmp = {}
    for label in res:
        if label == "alone_1":
            continue
        rows = []
        for a, b in zip(ref, res[label]["answers"]):
            n = min(len(a["ids"]), len(b["ids"]))
            first = next((i for i in range(n) if a["ids"][i] != b["ids"][i]), None)
            if first is None and len(a["ids"]) != len(b["ids"]):
                first = n
            diff_pos = sum(1 for i in range(n) if a["ids"][i] != b["ids"][i]) + abs(len(a["ids"]) - len(b["ids"]))
            gap = None
            if first is not None and first < len(a["top2"]) and len(a["top2"][first]) == 2:
                gap = a["top2"][first][0] - a["top2"][first][1]
            rows.append({"id": a["id"], "len_ref": len(a["ids"]), "len": len(b["ids"]), "first_diff": first,
                         "positions_differing": diff_pos, "ref_top1_top2_gap_at_first_diff": gap})
        cmp[label] = {"answers_differing": sum(1 for r in rows if r["first_diff"] is not None),
                      "tokens_ref": sum(r["len_ref"] for r in rows),
                      "positions_differing": sum(r["positions_differing"] for r in rows), "rows": rows}
    return cmp


def step_det(bi=False):
    name = "l2_detbi" if bi else "l2_det"
    env = {"VLLM_BATCH_INVARIANT": "1"} if bi else {}
    out = {"setup": "prefix cache off; 16 chat prompts greedy, 256 tokens at most; alone twice, 16 together, "
                    "among 64 twice; reference = alone_1"}
    try:
        with S.Server("vllm", M, tag=name, args=BASE + ["--no-enable-prefix-caching"], env=env) as srv:
            S.warmup(srv)
            out["server"] = describe(srv)
            res = det_runs(srv)
            out["runs"] = res
            out["compare"] = compare(res)
            for k, v in out["compare"].items():
                print(name, k, v["answers_differing"], v["positions_differing"], "of", v["tokens_ref"], flush=True)
            if bi:
                cost = {}
                for users, n in ((1, 8), (64, 128)):
                    reps = []
                    for rep in range(REPEATS):
                        recs, t0, t1 = send(srv, random_bodies(n, S.seed_for("l2_bi_cost", users, rep), {}), users)
                        reps.append(summary(recs, t0, t1))
                    cost[f"c{users}"] = {"reps": reps, "tpot_ms": S.med_spread([x["tpot_ms_median"] for x in reps]),
                                         "out_tok_s": S.med_spread([x["out_tok_s"] for x in reps])}
                    print("bi cost", users, cost[f"c{users}"]["tpot_ms"]["median"], flush=True)
                out["cost"] = cost
    except Exception as e:  # noqa: BLE001
        out["error"] = repr(e)[:3000].replace(os.path.expanduser("~"), "~")
        print(name, "FAILED", out["error"][:500], flush=True)
    # the full record (every position's top-2 log-probabilities) goes outside the repo; the committed file keeps the ids
    # and the top-2 at each answer's first difference
    keep = os.path.join(S.DATA, "l2")
    os.makedirs(keep, exist_ok=True)
    with open(os.path.join(keep, name + "_full.json"), "w") as f:
        json.dump(out, f)
    for label, run in out.get("runs", {}).items():
        for k, a in enumerate(run["answers"]):
            firsts = {c["rows"][k]["first_diff"] for c in out["compare"].values() if c["rows"][k]["first_diff"] is not None}
            a["top2_at_first_diffs"] = {str(i): a["top2"][i] for i in sorted(firsts) if i < len(a["top2"])}
            del a["top2"]
    save(name, out)


# ------------------------------------------------------------------ step hf
def step_hf():
    import torch
    from transformers import AutoModelForCausalLM
    S.require_lock()
    desk = json.load(open(os.path.join(OUT, "l2_desk.json")))
    pol = desk["polar"]
    seq = pol["prompt_ids"] + pol["ids"]
    torch.set_num_threads(8)
    dev = "cuda:0"
    model = AutoModelForCausalLM.from_pretrained(M, revision=S.REVISIONS[M], dtype=torch.bfloat16).to(dev).eval()
    with torch.inference_mode():
        logits = model(torch.tensor([seq], device=dev)).logits[0].float()      # [len, 152064]
    P0 = len(pol["prompt_ids"])
    L = logits[P0 - 1: P0 - 1 + len(pol["ids"])].cpu()                       # row t predicts answer token t
    del logits
    torch.cuda.empty_cache()
    lp = torch.log_softmax(L, -1)
    # agreement with the desk's top-20 log-probabilities
    tok = S.tokenizer(M)
    maxdiff, top1_same = 0.0, 0
    for t, d in enumerate(pol["top20"]):
        if not d:
            continue
        top = lp[t].topk(20)
        hf_tok = {tok.decode([i]): float(v) for v, i in zip(top.values, top.indices)}
        for s, v in d.items():
            if s in hf_tok:
                maxdiff = max(maxdiff, abs(hf_tok[s] - v))
        top1_same += int(int(L[t].argmax()) == pol["ids"][t])
    ent = -(lp.exp() * lp).sum(-1)
    p1 = lp.exp().max(-1).values
    pos = {"entropy": [round(float(x), 4) for x in ent], "top1_p": [round(float(x), 5) for x in p1]}
    padded = L[:, 151665:]
    stats = {"rows": int(L.shape[1]), "padded_rows": int(padded.shape[1]),
             "padded_logit_max": float(padded.max()), "padded_logit_min": float(padded.min()),
             "learned_logit_min": float(L[:, :151665].min()),
             "padded_prob_max": float(lp[:, 151665:].exp().max())}
    # the matmul check: one row alone against the same row inside a batch of 64 (bf16, the 7B's first MLP weight)
    W = model.model.layers[0].mlp.gate_proj.weight.detach()                    # [18944, 3584]
    g = torch.Generator(device=dev).manual_seed(0)
    X = torch.randn(64, W.shape[1], device=dev, dtype=torch.bfloat16, generator=g)
    mm = {}
    with torch.inference_mode():
        alone = X[:1] @ W.T
        for n in (1, 2, 4, 8, 16, 32, 64, 128):
            Xb = torch.cat([X, X])[:n] if n > 64 else X[:n]
            yb = (Xb @ W.T)[:1]
            d = (alone.float() - yb.float()).abs()
            mm[n] = {"max_abs_diff": float(d.max()), "elements_differing": int((d > 0).sum()), "of": int(d.numel())}
        rep = [(X[:1] @ W.T) for _ in range(5)]
        mm["alone_repeat_identical"] = all(torch.equal(rep[0], x) for x in rep)
    out = {"model": M, "revision": S.REVISIONS[M], "dtype": "bfloat16", "engine": "transformers (not the desk)",
           "positions": len(pol["ids"]), "agreement": {"max_abs_logprob_diff_top20": maxdiff,
                                                         "argmax_equals_desk_token": top1_same},
           "per_position": pos, "padded": stats, "matmul": mm, "torch": torch.__version__,
           "matmul_note": "y = x @ W.T for W = layer 0 gate_proj (18,944 x 3,584, bf16); the first row's output computed "
                          "with n rows in the batch, compared with n = 1"}
    save("l2_hf", out)
    # full-vocabulary rows for a few positions, for exact counts in l2_numbers.py (float32, npy, not committed)
    import numpy as np
    keep = os.path.join(S.DATA, "l2")
    os.makedirs(keep, exist_ok=True)
    np.save(os.path.join(keep, "polar_logits.npy"), L.numpy().astype(np.float32))
    print("saved logits", L.shape, "agreement", out["agreement"], "padded", stats, flush=True)


if __name__ == "__main__":
    steps = {"desk": step_desk, "det": step_det, "detbi": lambda: step_det(bi=True), "hf": step_hf}
    for a in sys.argv[1:]:
        print("== step", a, time.strftime("%H:%M:%S"), flush=True)
        steps[a]()
