"""build_numbers.py: numbers.json (every canonical number a lesson may quote, each with its source) and figdata.js (the
figures' data) from runs/*.json and published.json. CPU only, a second.  ~/kb_data/inference/venv/bin/python build_numbers.py

Measured numbers are medians over repeats with their spread ((max - min) / median); calculated numbers say how.
check_world.py recomputes everything from the run files and fails on any mismatch.
"""
import json, os, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
HW = os.path.join(HERE, "../../../topic_hardware/src/world/numbers.json")

# The bench's own numbers, quoted from the hardware world (not re-measured here)
DRAM_GBPS = 1684          # hardware world README: DRAM read, x.sum() over 4 GiB (runs/memory.json)
BF16_TFLOPS = 220.7       # hardware world README: the 8192 bf16 matmul
# Qwen2.5 configs (config.json of each pinned revision)
CFG = {"7B": dict(layers=28, hidden=3584, heads=28, kv_heads=4, head=128, inter=18944, vocab=152064, tied=False, params=7_615_616_512),
       "0.5B": dict(layers=24, hidden=896, heads=14, kv_heads=2, head=64, inter=4864, vocab=151936, tied=True, params=494_032_768),
       "14B": dict(layers=48, hidden=5120, heads=40, kv_heads=8, head=128, inter=13824, vocab=152064, tied=False, params=14_770_033_664)}


def load(name):
    p = os.path.join(RUNS, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else None


def med(v):
    return statistics.median(v)


def spread(v):
    m = med(v)
    return (max(v) - min(v)) / m if m else 0.0


def get(d, *path):
    for k in path:
        d = d[k]
    return d


def model_bytes(c):
    """Multiplied weights per decode token (bytes in bf16), the counting rule: every weight that is multiplied; the input
    table is looked up (one row per token), so it does not count when it is not tied to the output layer."""
    emb = c["vocab"] * c["hidden"]
    per_layer = (c["hidden"] * c["heads"] * c["head"] + c["heads"] * c["head"]          # q with bias
                 + 2 * (c["hidden"] * c["kv_heads"] * c["head"] + c["kv_heads"] * c["head"])  # k, v with bias
                 + c["heads"] * c["head"] * c["hidden"]                               # o
                 + 3 * c["hidden"] * c["inter"] + 2 * c["hidden"])                    # mlp, two norms
    body = c["layers"] * per_layer + c["hidden"]                                      # + final norm
    out_layer = emb                                                                   # the output layer (tied or not)
    total = body + emb + (0 if c["tied"] else out_layer)
    multiplied = body + out_layer
    return {"params_total": total, "input_table_params": emb, "multiplied_params": multiplied,
            "multiplied_gb_bf16": multiplied * 2 / 1e9, "kv_bytes_per_token_bf16": 2 * c["layers"] * c["kv_heads"] * c["head"] * 2}


def compute():
    N = {}

    def put(key, value, unit, source, how=None, sp=None, **kw):
        e = {"value": value, "unit": unit, "source": source}
        if how:
            e["how"] = how
        if sp is not None:
            e["spread"] = sp
        e.update(kw)
        N[key] = e

    # ---------------- models (calculated from config.json)
    for m, c in CFG.items():
        b = model_bytes(c)
        put(f"model.{m}.multiplied_gb", round(b["multiplied_gb_bf16"], 3), "GB per decode step (bf16)",
            "calculated from config.json", "multiplied weights x 2 bytes; the untied input table is looked up, not read")
        put(f"model.{m}.input_table_gb", round(b["input_table_params"] * 2 / 1e9, 3), "GB", "calculated from config.json",
            "vocabulary x hidden x 2 bytes")
        put(f"model.{m}.kv_bytes_per_token", b["kv_bytes_per_token_bf16"], "bytes (bf16)", "calculated from config.json",
            "2 (K and V) x layers x KV heads x head size x 2 bytes")
        put(f"model.{m}.floor_ms", round(b["multiplied_gb_bf16"] * 1e9 / (DRAM_GBPS * 1e9) * 1e3, 3), "ms per decode step at batch 1",
            "calculated", f"multiplied bytes / {DRAM_GBPS} GB/s (the bench's measured DRAM read, hardware world)")
        put(f"model.{m}.params_check", b["params_total"], "parameters", "calculated from config.json",
            "must equal the published parameter count", expected=c["params"])

    # ---------------- toy server
    t = load("toy_test")
    if t:
        put("toy.test_pass_float32", t["pass"], "bool", "runs/toy_test.json", "all four stages token for token equal to HF generate in float32")
        for st, r in t["results"]["bfloat16"].items():
            put(f"toy.bf16_identical.{st}", r["identical_requests"], f"of {r['of']} requests", "runs/toy_test.json")
    tb = load("toy_bench")
    if tb:
        for st, r in tb["one_request"]["stages"].items():
            for tokno, ms in r["step_ms_at"].items():
                put(f"toy.step_ms.{st}.token{tokno}", ms, "ms per decode step", "runs/toy_bench.json", "median of 3 repeats")
            put(f"toy.prefill_ms.{st}", round(r["prefill_ms"], 3), "ms (512-token prompt)", "runs/toy_bench.json")
        for u, kinds in tb["users"]["runs"].items():
            for k, r in kinds.items():
                put(f"toy.users{u}.{k}.useful_tok_s", round(r["useful_tok_s"], 1), "useful output tokens/s", "runs/toy_bench.json",
                    sp=round(r["spread_useful_tok_s"], 3), repeats=r["repeats"])
                put(f"toy.users{u}.{k}.ttft_ms", round(r["ttft_ms_median"], 1), "ms (median)", "runs/toy_bench.json")
                put(f"toy.users{u}.{k}.latency_ms", round(r["latency_ms_median"], 1), "ms (median)", "runs/toy_bench.json")
                if "wasted_slot_share" in r:
                    put(f"toy.users{u}.{k}.wasted_slots", round(r["wasted_slot_share"], 3), "share of batch slots", "runs/toy_bench.json")

    # ---------------- naive HF server
    nv = load("naive_hf")
    if nv:
        for name, r in nv["models"].items():
            m = "7B" if "7B" in name else "0.5B"
            put(f"naive.{m}.ttft_ms", round(r["batch1"]["ttft_ms"]["median"], 2), "ms (512-token prompt)", "runs/naive_hf.json",
                sp=round(r["batch1"]["ttft_ms"]["spread"], 3), repeats=5)
            put(f"naive.{m}.tpot_ms", round(r["batch1"]["tpot_ms"], 3), "ms per output token", "runs/naive_hf.json",
                "(median full 256-token run - median first-token run) / 255")
            for b in (8, 64):
                s = r[f"static{b}"]
                put(f"naive.{m}.static{b}.out_slot_waste", round(s["out_slot_waste"], 3), "share", "runs/naive_hf.json")
                put(f"naive.{m}.static{b}.prompt_pad_waste", round(s["prompt_pad_waste"], 3), "share", "runs/naive_hf.json")
                put(f"naive.{m}.static{b}.useful_tok_s", round(s["useful_tok_s"], 1), "tokens/s", "runs/naive_hf.json",
                    sp=round(s["e2e_s"]["spread"], 3))
                put(f"naive.{m}.uniform{b}.tok_s", round(r[f"uniform{b}"]["tok_s"], 1), "tokens/s", "runs/naive_hf.json")
        if "7B" in str(nv["models"].keys()):
            r = [v for k, v in nv["models"].items() if "7B" in k][0]
            put("naive.7B.floor_fraction", round(N["model.7B.floor_ms"]["value"] / r["batch1"]["tpot_ms"], 3), "floor / measured",
                "calculated", "model.7B.floor_ms / naive.7B.tpot_ms")

    # ---------------- vLLM
    def level_numbers(prefix, d, src):
        for c, lv in d["levels"].items():
            for k, v in lv["combined"].items():
                if v["median"] is not None:
                    put(f"{prefix}.c{c}.{k}", round(v["median"], 3), "", src, sp=round(v["spread"], 3) if v["spread"] is not None else None,
                        repeats=len(v["values"]))
        fl = d["server"]["from_log"]
        for k in ("kv_tokens", "kv_blocks", "kv_gib", "weights_gib", "graph_capture_s", "attention_backend"):
            if k in fl:
                put(f"{prefix}.server.{k}", fl[k], "", src + " (server log)")
        put(f"{prefix}.server.ready_s", d["server"]["ready_s"], "s from start to healthy", src)

    sw = load("vllm_sweep")
    if sw:
        level_numbers("vllm.sweep", sw, "runs/vllm_sweep.json")
        tp1 = N["vllm.sweep.c1.tpot_ms.median"]["value"]
        put("vllm.floor_fraction_c1", round(N["model.7B.floor_ms"]["value"] / tp1, 3), "floor / measured", "calculated",
            "model.7B.floor_ms / vllm.sweep.c1.tpot_ms.median")
        put("vllm.kv_requests_of_768", round(N["vllm.sweep.server.kv_tokens"]["value"] / 768, 1), "requests", "calculated",
            "KV tokens / (512 + 256)")
        c = CFG["7B"]
        flops_req = 512 * (model_bytes(c)["multiplied_params"] - c["vocab"] * c["hidden"]) * 2 + 256 * model_bytes(c)["multiplied_params"] * 2
        put("vllm.flop_per_request", round(flops_req / 1e12, 3), "TFLOP (512 in, 256 out)", "calculated",
            "512 x 2 x (multiplied - output layer) + 256 x 2 x multiplied (attention left out)")
        best = max(sw["levels"], key=lambda k: N[f"vllm.sweep.c{k}.out_tok_s"]["value"])
        rps = N[f"vllm.sweep.c{best}.req_s"]["value"]
        put("vllm.achieved_tflops_at_best", round(rps * flops_req / 1e12, 1), "TFLOP/s", "calculated",
            f"requests/s at {best} users x TFLOP per request", users=int(best))
        put("vllm.achieved_fraction_of_matmul", round(rps * flops_req / 1e12 / BF16_TFLOPS, 3), "of 220.7 TFLOP/s", "calculated")
    cp = load("vllm_cap512")
    if cp:
        level_numbers("vllm.cap512", cp, "runs/vllm_cap512.json")
        pre = [r["metrics"].get("preemptions", 0) for r in cp["levels"]["512"]["repeats"]]
        put("vllm.cap512.preemptions", med(pre), "requests preempted per run (median)", "runs/vllm_cap512.json /metrics",
            sp=round(spread(pre), 3) if med(pre) else None, values=pre)
        run = [r["gauges"].get("running_max") for r in cp["levels"]["512"]["repeats"]]
        put("vllm.cap512.running_max", med(run), "requests", "runs/vllm_cap512.json /metrics gauge")
    one = load("vllm_one")
    if one:
        for k, v in one["combined"].items():
            if v["median"] is not None:
                put(f"vllm.one.{k}", round(v["median"], 3), "", "runs/vllm_one.json", sp=round(v["spread"], 3))
        for ph in one["repeats"][0]["phases"]:
            if ph.endswith("_mean_ms"):
                vals = [r["phases"][ph] for r in one["repeats"]]
                put(f"vllm.one.phase.{ph}", round(med(vals), 3), "ms (mean per request, median of repeats)",
                    "runs/vllm_one.json (vLLM's histograms)", sp=round(spread(vals), 3))
        if one.get("text"):
            tt = [r["text"]["summary"]["ttft_ms"]["median"] for r in one["text"]["repeats"]]
            ti = [r["ids"]["summary"]["ttft_ms"]["median"] for r in one["text"]["repeats"]]
            ct = [r["client_template_tokenize_ms"] for r in one["text"]["repeats"]]
            put("vllm.one.text_ttft_ms", round(med(tt), 2), "ms", "runs/vllm_one.json", sp=round(spread(tt), 3))
            put("vllm.one.ids_ttft_ms", round(med(ti), 2), "ms", "runs/vllm_one.json", sp=round(spread(ti), 3))
            put("vllm.one.template_tokenize_ms_client", round(med(ct), 3), "ms per prompt (CPU, client side)", "runs/vllm_one.json")
    pf = load("vllm_prefix")
    if pf:
        for k, r in pf["runs"].items():
            if k.startswith("server"):
                continue
            for kk, v in r["combined"].items():
                if v["median"] is not None:
                    put(f"vllm.prefix.{k}.{kk}", round(v["median"], 3), "", "runs/vllm_prefix.json", sp=round(v["spread"], 3))
            hits = [x["metrics"].get("prefix_hit_rate") for x in r["repeats"] if x["metrics"].get("prefix_hit_rate") is not None]
            if hits:
                put(f"vllm.prefix.{k}.hit_rate", round(med(hits), 4), "share of prompt tokens", "runs/vllm_prefix.json /metrics")
        for c in (1, 16):
            a, b = N.get(f"vllm.prefix.off_c{c}.ttft_ms.median"), N.get(f"vllm.prefix.on_c{c}.ttft_ms.median")
            if a and b:
                put(f"vllm.prefix.c{c}.ttft_speedup", round(a["value"] / b["value"], 2), "x", "calculated", "off / on")
            a, b = N.get(f"vllm.prefix.off_c{c}.req_s"), N.get(f"vllm.prefix.on_c{c}.req_s")
            if a and b:
                put(f"vllm.prefix.c{c}.req_s_gain", round(b["value"] / a["value"], 2), "x", "calculated", "on / off")
    ck = load("vllm_chunk")
    if ck:
        for mode, r in ck["runs"].items():
            for load_ in ("chat", "docs"):
                for key, pth in (("itl_median", ("itl_ms", "median")), ("itl_p99", ("itl_ms", "p99")), ("itl_max", ("itl_ms", "max")),
                                 ("ttft_median", ("ttft_ms", "median")), ("tpot_median", ("tpot_ms", "median"))):
                    vals = [get(x["loads"][load_]["summary"], *pth) for x in r["repeats"] if x["loads"][load_]["summary"].get(pth[0])]
                    if vals:
                        put(f"vllm.chunk.{mode}.{load_}.{key}", round(med(vals), 2), "ms", "runs/vllm_chunk.json", sp=round(spread(vals), 3))
    be = load("vllm_backend")
    if be:
        for k, r in be["runs"].items():
            if k.startswith("server"):
                put(f"vllm.backend.{k}.selected", r["from_log"].get("attention_backend"), "", "runs/vllm_backend.json (server log)")
                continue
            for kk in ("out_tok_s", "tpot_ms.median", "ttft_ms.median", "itl_ms.p99"):
                v = r["combined"][kk]
                put(f"vllm.backend.{k}.{kk}", round(v["median"], 3), "", "runs/vllm_backend.json", sp=round(v["spread"], 3))

    # ---------------- SGLang and the stream question
    sg = load("sglang_sweep")
    if sg:
        level_numbers("sglang.sweep", sg, "runs/sglang_sweep.json")
        for k in ("kv_tokens", "max_running_requests", "chunked_prefill_size", "mem_fraction_static"):
            if k in sg["server"]["from_log"]:
                put(f"sglang.server.{k}", sg["server"]["from_log"][k], "", "runs/sglang_sweep.json (server log)")
        run = [r["gauges"].get("running_max") for r in sg["levels"]["512"]["repeats"] if r["gauges"].get("running_max") is not None]
        if run:
            put("sglang.c512.running_max", med(run), "requests", "runs/sglang_sweep.json /metrics gauge")
    sc = load("stream_check")
    if sc:
        for k, r in sc["runs"].items():
            if k.startswith("server"):
                continue
            s = r["summary"]
            put(f"stream.{k}.tokens_per_chunk", round(s["tokens_per_chunk"]["mean"], 4), "tokens per streamed chunk (mean)", "runs/stream_check.json")
            put(f"stream.{k}.itl_p99", round(s["itl_ms"]["p99"], 2), "ms (gap per chunk)", "runs/stream_check.json")
            put(f"stream.{k}.token_gap_p99", round(s["token_gap_ms"]["p99"], 2), "ms (gap per token)", "runs/stream_check.json")
            put(f"stream.{k}.tpot_median", round(s["tpot_ms"]["median"], 2), "ms", "runs/stream_check.json")
            if r.get("gauges", {}).get("running_max") is not None:
                put(f"stream.{k}.running_max", r["gauges"]["running_max"], "requests (most running at once)", "runs/stream_check.json /metrics gauge")
                put(f"stream.{k}.kv_usage_max", r["gauges"].get("kv_usage_max"), "share of the KV pool (peak)", "runs/stream_check.json /metrics gauge")
            put(f"stream.{k}.out_tokens_ok", s["out_tokens"] == s["completed"] * 256, "bool", "runs/stream_check.json",
                "every request returned exactly 256 tokens")

    # ---------------- 14B, smoke, client check
    bg = load("big14")
    if bg:
        for k, v in bg["one_gpu"].items():
            put(f"big14.one_gpu.{k}.started", v["started"], "bool", "runs/big14.json")
            if v.get("from_log", {}).get("weights_gib") is not None:
                put(f"big14.one_gpu.{k}.weights_gib", v["from_log"]["weights_gib"], "GiB of weights loaded on one card", "runs/big14.json (server log)")
            if v.get("from_log", {}).get("kv_tokens") is not None:
                put(f"big14.one_gpu.{k}.kv_tokens", v["from_log"]["kv_tokens"], "tokens", "runs/big14.json (server log)")
        if bg["tp2"].get("start", {}).get("started"):
            for c in ("1", "16", "64", "256"):
                if c in bg["tp2"]:
                    for kk in ("out_tok_s", "tpot_ms.median", "ttft_ms.median"):
                        v = bg["tp2"][c]["combined"][kk]
                        put(f"big14.tp2.c{c}.{kk}", round(v["median"], 3), "", "runs/big14.json", sp=round(v["spread"], 3))
            fl = bg["tp2"]["start"]["from_log"]
            if "kv_tokens" in fl:
                put("big14.tp2.kv_tokens", fl["kv_tokens"], "tokens", "runs/big14.json (server log)")
    sm = load("smoke")
    if sm:
        for k, v in sm.items():
            if k.endswith("_start"):
                put(f"smoke.{k[:-6]}.started", v["started"], "bool", "runs/smoke.json (one run, not canonical)")
            elif isinstance(v, dict) and "summary" in v:
                s = v["summary"]
                put(f"smoke.{k}.out_tok_s", round(s["out_tok_s"], 1), "tokens/s (one run)", "runs/smoke.json")
                put(f"smoke.{k}.tpot_median", round(s["tpot_ms"]["median"], 3), "ms (one run)", "runs/smoke.json")
                if v["metrics"].get("spec_acceptance_rate") is not None:
                    put(f"smoke.{k}.acceptance", round(v["metrics"]["spec_acceptance_rate"], 3), "share of drafted tokens", "runs/smoke.json")
        for g, rows in sm.get("llamacpp", {}).items():
            if isinstance(rows, list):
                for r in rows:
                    test = f"pp{r['n_prompt']}" if r["n_gen"] == 0 else f"tg{r['n_gen']}"
                    put(f"smoke.llamacpp.{g.replace('.gguf', '')}.{test}", round(r["avg_ts"], 1), "tokens/s (llama-bench, 3 reps)", "runs/smoke.json")
    cc = load("client_check")
    if cc:
        for k, r in cc["runs"].items():
            if k.startswith("vllm_bench"):
                put(f"client.{k}.out_tok_s", round(r["output_throughput"], 1), "tokens/s", "runs/client_check.json")
                put(f"client.{k}.tpot_median", round(r["median_tpot_ms"], 3), "ms", "runs/client_check.json")
            else:
                put(f"client.{k}.out_tok_s", round(r["summary"]["out_tok_s"], 1), "tokens/s", "runs/client_check.json")
                put(f"client.{k}.tpot_median", round(r["summary"]["tpot_ms"]["median"], 3), "ms", "runs/client_check.json")
    return N


def figdata(N):
    """The figures' data: the request timeline, a static batch, the sweep, a KV grid, the token gaps."""
    F = {}
    g = lambda k, d=None: N[k]["value"] if k in N else d
    F["card"] = {"model": "Qwen2.5-7B-Instruct, bf16", "engine": "vLLM 0.35.0", "weights_gb": g("model.7B.multiplied_gb"),
                 "floor_ms": g("model.7B.floor_ms"), "dram_gbps": DRAM_GBPS, "tpot_c1": g("vllm.sweep.c1.tpot_ms.median"),
                 "tok_s_max": g("vllm.sweep.c256.out_tok_s"), "users_max": 256, "tpot_max": g("vllm.sweep.c256.tpot_ms.median"),
                 "kv_tokens": g("vllm.sweep.server.kv_tokens"), "kv_per_token_kib": g("model.7B.kv_bytes_per_token", 0) / 1024}
    q = g("vllm.one.phase.request_queue_time_seconds_mean_ms", 0.1)
    pre = g("vllm.one.phase.request_prefill_time_seconds_mean_ms", 35)
    dec = g("vllm.one.phase.request_decode_time_seconds_mean_ms", 2500)
    ttft = g("vllm.one.ttft_ms.median", 36)
    http = max(0.0, ttft - q - pre)                       # first-token time not inside vLLM's queue or prefill histograms
    F["one"] = {"segs": [{"kind": "http", "ms": round(http, 2)}, {"kind": "queue", "ms": round(q, 3)},
                         {"kind": "prefill", "ms": round(pre, 2), "label": "prefill"},
                         {"kind": "decode", "ms": round(dec, 1), "steps": 255, "label": "255 decode steps"}],
                "caption": f"vLLM, the 7B, one user: 512 tokens in, 256 out. First token {fmt(ttft)} ms, then "
                           f"{fmt(g('vllm.one.tpot_ms.median', 9.7))} ms per token (medians of 3 repeats of 20 requests; "
                           "queue, prefill and decode from vLLM's own histograms; the first part is the rest of the first-token time: HTTP, "
                           "the server front end and the first token's way back; the prompt is sent as token ids, so no chat template)."}
    # a static batch of 8 from the naive run's lengths: drawn from the recorded seed (r_naive.py: seed_for("naive", model,
    # "static", 8)); each row is drawn at the batch's measured time per step (the whole call / the longest answer), prefill
    # included in the steps (the run did not time the batch's prefill apart)
    import random, hashlib
    r2 = random.Random(int(hashlib.sha256("naive/Qwen/Qwen2.5-0.5B-Instruct/static/8".encode()).hexdigest()[:8], 16))
    plens, olens = [r2.randint(32, 512) for _ in range(8)], [r2.randint(16, 256) for _ in range(8)]
    nv = load("naive_hf")
    s8 = [v for k, v in nv["models"].items() if "0.5B" in k][0]["static8"] if nv else None
    if s8:
        assert sum(olens) == s8["useful_out_tokens"] and max(olens) == s8["longest_out"], "static8 lengths do not match the run"
    step = (s8["e2e_s"]["median"] / max(olens) * 1e3) if s8 else 6.0
    rows = []
    for i, o in enumerate(olens):
        rows.append({"label": f"request {i + 1}", "segs": [{"kind": "decode", "ms": round(o * step, 1)},
                                                          {"kind": "idle", "ms": round((max(olens) - o) * step, 1)}]})
    F["static8"] = {"rows": rows, "caption": f"Hugging Face generate(), the 0.5B, one static batch of 8 answers of 16 to 256 tokens: "
                                             f"every row runs until the longest is done ({fmt(100 * g('naive.0.5B.static8.out_slot_waste', 0.5), 0)}% of "
                                             f"the output slots wasted). Drawn from the run's lengths at its measured {fmt(step)} ms per batch step."}

    def pts(prefix):
        out = []
        for c in (1, 4, 16, 64, 256, 512):
            if f"{prefix}.c{c}.out_tok_s" in N:
                out.append([c, g(f"{prefix}.c{c}.out_tok_s"), g(f"{prefix}.c{c}.ttft_ms.median"), g(f"{prefix}.c{c}.tpot_ms.median"),
                            g(f"{prefix}.c{c}.itl_ms.p99")])
        return out
    F["sweep"] = {"vllm": pts("vllm.sweep"), "sglang": pts("sglang.sweep"),
                  "caption": "The 7B on GPU 0, 512 random tokens in and 256 out per request, users = requests in flight; medians of 3 repeats."}
    kvt = g("vllm.sweep.server.kv_tokens", 227328)
    blocks = []
    for r_, n in enumerate((640, 300, 130, 700)):          # four requests' token counts (illustrative)
        full, rest = divmod(n, 64)
        blocks += [{"r": r_}] * full + ([{"r": r_, "fill": rest}] if rest else [])
    blocks = [{"r": None, "shared": True}] * 0 + blocks + [{"r": None}] * 8
    F["kv"] = {"blocks": blocks, "names": {0: "request 1 (640 tokens)", 1: "request 2 (300)", 2: "request 3 (130)", 3: "request 4 (700)"},
               "kv_tokens": kvt, "caption": f"vLLM keeps the cache in blocks of 64 tokens; the 7B's pool on GPU 0 holds {fmt(kvt, 0)} "
                                            f"tokens = {fmt(kvt / 64, 0)} blocks. Four illustrative requests: only the last block of each is partly empty."}
    ck = load("vllm_chunk")
    F["gaps"] = {}
    if ck:
        for mode in ("on", "off"):
            rep = ck["runs"][mode]["repeats"][0]
            chats = rep["loads"]["chat"]["requests"][:6]
            docs = rep["loads"]["docs"]
            t0 = 4000.0
            streams = [{"label": f"user {i + 1}", "t": [c[0] for c in r["chunks_ms"]]} for i, r in enumerate(chats)]
            hi = max(x for s in streams for x in s["t"])
            marks = [{"t": 5000 + rep["loads"]["docs"]["delay_s"] * 0, "label": "long documents start arriving"}]
            F["gaps"][mode] = {"streams": streams, "marks": marks, "range": [t0, min(hi, t0 + 6000)]}
        F["gaps"]["caption_on"] = (f"Six of 16 streaming chats while 12,000-token documents arrive, chunked prefill on (2,048-token budget): "
                                   f"many short stalls (p99 gap {fmt(g('vllm.chunk.on.chat.itl_p99', 0))} ms).")
        F["gaps"]["caption_off"] = (f"The same with chunked prefill off: each document is one long step and every stream freezes "
                                    f"(longest gap {fmt(g('vllm.chunk.off.chat.itl_max', 0))} ms).")
    return F


def fmt(v, d=None):
    if v is None:
        return "?"
    if d is None:
        d = 0 if abs(v) >= 100 else 1 if abs(v) >= 10 else 2
    return f"{v:,.{d}f}"


def canonical_md(N):
    """README's canonical-numbers section, generated from numbers.json (check_world.py fails if README differs)."""
    def v(k, d=None):
        if k not in N or N[k]["value"] is None:
            return "?"
        x = N[k]["value"]
        return str(x) if isinstance(x, (bool, str)) else fmt(x, d)

    def sp(k):
        e = N.get(k)
        return f"{100 * e['spread']:.1f}%" if e and e.get("spread") is not None else ""
    L = ["Generated by `build_numbers.py` from `numbers.json` (do not edit by hand; `check_world.py` fails if it is stale). "
         "Medians of 3 repeats, spread = (max - min) / median; vLLM 0.35.0 on GPU 0, the 7B in bf16, attention backend "
         "FlashAttention 2 (vLLM's own choice here) unless a row says otherwise. Keys are `numbers.json` keys.", "",
         "**The decode floor and the naive server** (the 7B, batch 1, 512 tokens in, 256 out)", "",
         "| what | value | spread | key |", "|---|---|---|---|"]
    rows = [("weights read per decode step (counting rule)", v("model.7B.multiplied_gb") + " GB", "", "model.7B.multiplied_gb"),
            ("floor at 1,684 GB/s", v("model.7B.floor_ms") + " ms", "", "model.7B.floor_ms"),
            ("KV cache per token", v("model.7B.kv_bytes_per_token", 0) + " B", "", "model.7B.kv_bytes_per_token"),
            ("HF generate(): time per output token", v("naive.7B.tpot_ms") + " ms", "", "naive.7B.tpot_ms"),
            ("HF generate(): floor / measured", v("naive.7B.floor_fraction"), "", "naive.7B.floor_fraction"),
            ("HF generate(): first token", v("naive.7B.ttft_ms") + " ms", sp("naive.7B.ttft_ms"), "naive.7B.ttft_ms"),
            ("HF static batch of 8: output slots wasted", v("naive.7B.static8.out_slot_waste"), "", "naive.7B.static8.out_slot_waste"),
            ("HF static batch of 64: output slots wasted", v("naive.7B.static64.out_slot_waste"), "", "naive.7B.static64.out_slot_waste"),
            ("HF static batch of 64: useful tokens/s", v("naive.7B.static64.useful_tok_s"), sp("naive.7B.static64.useful_tok_s"), "naive.7B.static64.useful_tok_s"),
            ("HF uniform batch of 64 (no waste): tokens/s", v("naive.7B.uniform64.tok_s"), "", "naive.7B.uniform64.tok_s"),
            ("vLLM, one user: first token", v("vllm.one.ttft_ms.median") + " ms", sp("vllm.one.ttft_ms.median"), "vllm.one.ttft_ms.median"),
            ("vLLM, one user: time per output token", v("vllm.one.tpot_ms.median") + " ms", sp("vllm.one.tpot_ms.median"), "vllm.one.tpot_ms.median"),
            ("vLLM, one user: queue (vLLM histogram)", v("vllm.one.phase.request_queue_time_seconds_mean_ms") + " ms", "", "vllm.one.phase.request_queue_time_seconds_mean_ms"),
            ("vLLM, one user: prefill of 512 tokens (histogram)", v("vllm.one.phase.request_prefill_time_seconds_mean_ms") + " ms", sp("vllm.one.phase.request_prefill_time_seconds_mean_ms"), "vllm.one.phase.request_prefill_time_seconds_mean_ms"),
            ("vLLM, one user: decode (histogram)", v("vllm.one.phase.request_decode_time_seconds_mean_ms") + " ms", "", "vllm.one.phase.request_decode_time_seconds_mean_ms"),
            ("vLLM, chat prompt sent as text: first token", v("vllm.one.text_ttft_ms") + " ms", sp("vllm.one.text_ttft_ms"), "vllm.one.text_ttft_ms"),
            ("the same prompt sent as token ids: first token", v("vllm.one.ids_ttft_ms") + " ms", sp("vllm.one.ids_ttft_ms"), "vllm.one.ids_ttft_ms"),
            ("chat template + tokenize on the client (CPU)", v("vllm.one.template_tokenize_ms_client") + " ms", "", "vllm.one.template_tokenize_ms_client"),
            ("vLLM floor / measured at 1 user", v("vllm.floor_fraction_c1"), "", "vllm.floor_fraction_c1")]
    L += [f"| {a} | {b} | {c} | `{d}` |" for a, b, c, d in rows]
    for title, pre in (("vLLM", "vllm.sweep"), ("SGLang 1.0.1 (FlashInfer attention, its defaults)", "sglang.sweep")):
        L += ["", f"**The sweep, {title}** (512 random tokens in, 256 out, closed loop; `{pre}.c<users>.*`)", "",
              "| users | output tokens/s | first token median | first token p99 | per token median | per token p99 | gap per chunk p99 |",
              "|---|---|---|---|---|---|---|"]
        for c in (1, 4, 16, 64, 256, 512):
            k = f"{pre}.c{c}"
            L.append(f"| {c} | {v(k + '.out_tok_s')} ({sp(k + '.out_tok_s')}) | {v(k + '.ttft_ms.median')} ms | {v(k + '.ttft_ms.p99')} ms | "
                     f"{v(k + '.tpot_ms.median')} ms ({sp(k + '.tpot_ms.median')}) | {v(k + '.tpot_ms.p99')} ms | {v(k + '.itl_ms.p99')} ms |")
    L += ["", "| what | value | spread | key |", "|---|---|---|---|"]
    rows = [("vLLM KV cache (from its log)", v("vllm.sweep.server.kv_tokens", 0) + " tokens", "", "vllm.sweep.server.kv_tokens"),
            ("the same in 64-token blocks", v("vllm.sweep.server.kv_blocks", 0), "", "vllm.sweep.server.kv_blocks"),
            ("requests of 768 tokens that fit", v("vllm.kv_requests_of_768"), "", "vllm.kv_requests_of_768"),
            ("vLLM start to healthy", v("vllm.sweep.server.ready_s") + " s", "", "vllm.sweep.server.ready_s"),
            ("compute at the best level", v("vllm.achieved_tflops_at_best") + " TFLOP/s", "", "vllm.achieved_tflops_at_best"),
            ("of the bench's 220.7 TFLOP/s matmul", v("vllm.achieved_fraction_of_matmul"), "", "vllm.achieved_fraction_of_matmul"),
            ("512 users, max_num_seqs 512: output tokens/s", v("vllm.cap512.c512.out_tok_s"), sp("vllm.cap512.c512.out_tok_s"), "vllm.cap512.c512.out_tok_s"),
            ("the same: per token median / p99", v("vllm.cap512.c512.tpot_ms.median") + " / " + v("vllm.cap512.c512.tpot_ms.p99") + " ms", sp("vllm.cap512.c512.tpot_ms.median"), "vllm.cap512.c512.tpot_ms.*"),
            ("the same: longest gap in a stream", v("vllm.cap512.c512.itl_ms.max") + " ms", sp("vllm.cap512.c512.itl_ms.max"), "vllm.cap512.c512.itl_ms.max"),
            ("the same: requests preempted per run", v("vllm.cap512.preemptions"), sp("vllm.cap512.preemptions"), "vllm.cap512.preemptions"),
            ("the same: most requests running at once", v("vllm.cap512.running_max"), "", "vllm.cap512.running_max"),
            ("SGLang KV pool (its log)", v("sglang.server.kv_tokens", 0) + " tokens", "", "sglang.server.kv_tokens"),
            ("SGLang: most requests running at 256 users (stream run)", v("stream.sglang_c256.running_max", 0), "", "stream.sglang_c256.running_max"),
            ("SGLang: peak share of its KV pool in use at 256 users", v("stream.sglang_c256.kv_usage_max"), "", "stream.sglang_c256.kv_usage_max")]
    L += [f"| {a} | {b} | {c} | `{d}` |" for a, b, c, d in rows]
    L += ["", "**Prefix caching** (shared prompt: 2,048-token system prompt + a question, 32 tokens out; `vllm.prefix.*`)", "",
          "| users | caching | first token median | requests/s | prompt tokens from the cache |", "|---|---|---|---|---|"]
    for c in (1, 16):
        for m in ("on", "off"):
            k = f"vllm.prefix.{m}_c{c}"
            L.append(f"| {c} | {m} | {v(k + '.ttft_ms.median')} ms ({sp(k + '.ttft_ms.median')}) | {v(k + '.req_s')} | {v(k + '.hit_rate') if m == 'on' else 'none (caching off)'} |")
    L += ["", f"First token {v('vllm.prefix.c1.ttft_speedup')}x faster at 1 user and {v('vllm.prefix.c16.ttft_speedup')}x at 16; "
              f"{v('vllm.prefix.c16.req_s_gain')}x the requests per second at 16 users.", "",
          "**Chunked prefill** (16 users streaming 1,024-token chat answers while four 12,000-token documents arrive one after another; `vllm.chunk.*`)", "",
          "| chunked prefill | chat gap median | chat gap p99 | chat longest gap | document first token |", "|---|---|---|---|---|"]
    for m in ("on", "off"):
        k = f"vllm.chunk.{m}"
        L.append(f"| {m} | {v(k + '.chat.itl_median')} ms | {v(k + '.chat.itl_p99')} ms ({sp(k + '.chat.itl_p99')}) | "
                 f"{v(k + '.chat.itl_max')} ms ({sp(k + '.chat.itl_max')}) | {v(k + '.docs.ttft_median')} ms |")
    L += ["", "Both halves matter: on, every chat token during a document's prefill waits for a 2,048-token step (many gaps of "
              "about 130 ms, so the p99 is worse); off, each document is one step and every stream freezes for about 0.9 s "
              "(the longest gap is far worse).", "",
          "**Attention backends** (`vllm.backend.<backend>_c<users>.*`; `auto` is vLLM's choice, FlashAttention 2)", "",
          "| backend | 1 user: per token | 256 users: output tokens/s | 256 users: per token | 256 users: gap p99 |", "|---|---|---|---|---|"]
    for be in ("auto", "FLASH_ATTN", "TRITON_ATTN", "FLASHINFER"):
        k1, k2 = f"vllm.backend.{be}_c1", f"vllm.backend.{be}_c256"
        L.append(f"| {be} | {v(k1 + '.tpot_ms.median')} ms ({sp(k1 + '.tpot_ms.median')}) | {v(k2 + '.out_tok_s')} ({sp(k2 + '.out_tok_s')}) | "
                 f"{v(k2 + '.tpot_ms.median')} ms | {v(k2 + '.itl_ms.p99')} ms |")
    L += ["", "**The stream question** (one repeat each, 512 in, 256 out; `stream.<engine>_c<users>.*`)", "",
          "| engine, users | tokens per streamed chunk | gap per chunk p99 | gap per token p99 | per token median |", "|---|---|---|---|---|"]
    for e in ("vllm", "sglang"):
        for c in (64, 256):
            k = f"stream.{e}_c{c}"
            L.append(f"| {e}, {c} | {v(k + '.tokens_per_chunk', 3)} | {v(k + '.itl_p99')} ms | {v(k + '.token_gap_p99')} ms | {v(k + '.tpot_median')} ms |")
    L += ["", "**The 14B** (Qwen2.5-14B-Instruct, bf16; `big14.*`)", "", "| what | value | key |", "|---|---|---|"]
    for k, lab in (("big14.one_gpu.default_context.started", "one card, context 32,768: starts"),
                   ("big14.one_gpu.context_4096.started", "one card, context 4,096: starts"),
                   ("big14.one_gpu.default_util_context_4096.started", "one card, context 4,096, vLLM's default memory (all of the card): starts"),
                   ("big14.one_gpu.context_4096.weights_gib", "one card: weights loaded (GiB) before vLLM gives up (no memory left for KV blocks at 0.9)"),
                   ("big14.tp2.kv_tokens", "two cards (tensor parallel 2): KV tokens"),
                   ("big14.tp2.c1.tpot_ms.median", "two cards, 1 user: ms per token"),
                   ("big14.tp2.c256.tpot_ms.median", "two cards, 256 users: ms per token (KV-bound: requests preempted)"),
                   ("big14.tp2.c16.out_tok_s", "two cards, 16 users: output tokens/s"),
                   ("big14.tp2.c64.out_tok_s", "two cards, 64 users: output tokens/s"),
                   ("big14.tp2.c256.out_tok_s", "two cards, 256 users: output tokens/s"),
                   ("model.14B.floor_ms", "floor on one card, ms (28.0 GB / 1,684 GB/s; half of it per card at tensor parallel 2)")):
        L.append(f"| {lab} | {v(k)} | `{k}` |")
    L += ["", "**The toy server** (the 0.5B; `toy.*`): all four stages match HF generate token for token in float32: "
              f"{v('toy.test_pass_float32')}. Per step at token 256 of a 512-token prompt: no cache {v('toy.step_ms.i.token256')} ms, "
              f"KV cache {v('toy.step_ms.ii.token256')} ms. Useful tokens/s at 64 users: static batching {v('toy.users64.iii.useful_tok_s')}, "
              f"continuous batching {v('toy.users64.iv.useful_tok_s')}; first token at 64 users: static {v('toy.users64.iii.ttft_ms')} ms, "
              f"continuous {v('toy.users64.iv.ttft_ms')} ms.", "",
          "**The client** (`client.*`): the desk's client against `vllm bench serve` on the same server, 1 user "
              f"{v('client.logprobs_c1.out_tok_s')} vs {v('client.vllm_bench_c1.out_tok_s')} tokens/s, 256 users "
              f"{v('client.logprobs_c256.out_tok_s')} vs {v('client.vllm_bench_c256.out_tok_s')}.", "",
          "**Smoke runs** (one run each, not canonical; `smoke.*`): see `runs/smoke.json`; each lesson measures its own with repeats."]
    sm = [k for k in N if k.startswith("smoke.") and (k.endswith(".tpot_median") or k.endswith(".acceptance") or ("c256" in k and k.endswith(".out_tok_s")) or k.endswith(".started") and N[k]["value"] is False)]
    if sm:
        L += ["", "| run | value |", "|---|---|"] + [f"| `{k}` | {v(k)} |" for k in sm]
    return "\n".join(L) + "\n"


def write_readme(N, check=False):
    p = os.path.join(HERE, "README.md")
    s = open(p).read()
    a, b = "<!-- canonical:start -->\n", "<!-- canonical:end -->"
    i, j = s.index(a) + len(a), s.index(b)
    new = s[:i] + canonical_md(N) + s[j:]
    if check:
        return new == s
    open(p, "w").write(new)
    return True


if __name__ == "__main__":
    N = compute()
    for k, v in N.items():
        if k.endswith("params_check") and v["value"] != v["expected"]:
            raise SystemExit(f"{k}: {v['value']} != {v['expected']}")
    json.dump(N, open(os.path.join(HERE, "numbers.json"), "w"), indent=1)
    F = figdata(N)
    with open(os.path.join(HERE, "figdata.js"), "w") as f:
        f.write("window.INFW_FIG=" + json.dumps(F, separators=(",", ":")) + ";\n")
    write_readme(N)
    print(len(N), "numbers;", "figdata", len(json.dumps(F)) // 1024, "KiB")
