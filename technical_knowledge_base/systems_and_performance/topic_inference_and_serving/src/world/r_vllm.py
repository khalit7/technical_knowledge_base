"""r_vllm.py: the canonical vLLM runs on the desk (README.md, "The canonical numbers"). Qwen2.5-7B-Instruct, bf16, GPU 0.

  sh gpu.sh inf-world ~/kb_data/inference/venv/bin/python r_vllm.py <step> [<step> ...]
Steps (each writes runs/vllm_<step>.json; times are for the whole step):
  one      one user's request timed in parts: 20 requests one at a time (512 random tokens in, 256 out), the client's
           first-token time and time per output token beside vLLM's own phase histograms (queue, prefill, decode,
           end to end). 3 repeats. (~2 min)
  sweep    users 1, 4, 16, 64, 256, 512 (closed loop), 512 in, 256 out, end-of-sequence ignored, a seed per level and
           repeat. 3 repeats. (~10 min)
  cap512   the same at 512 users with --max-num-seqs 512: the KV cache binds instead of the 256 cap (preemptions).
           3 repeats. (~4 min)
  prefix   the shared-prompt workload (2,048-token system prompt + a question, 32 tokens out), 1 user (20 requests)
           and 16 users (128 requests), prefix caching on (default) and off; the cache is emptied before each repeat.
           3 repeats. (~5 min)
  chunk    16 users streaming chats (1,024 tokens each, end-of-sequence ignored) while 4 long documents (12,000
           tokens) arrive one after another from 5 s in; chunked prefill on (default, 2,048-token budget) and off
           (--no-enable-chunked-prefill --max-num-batched-tokens 16384). Every token's arrival kept for one repeat.
           3 repeats. (~6 min)
  backend  1 and 256 users with each attention backend that runs here: Triton (the probe's), FlashInfer and
           FlashAttention 2 (the desk's; README, "Kernels"). 3 repeats. (~8 min)
"""
import json, os, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import serve_lib as S

M = S.MODEL_7B
BASE = ["--gpu-memory-utilization", "0.9"]       # the desk's one deliberate setting (README: "The engines")
REPEATS = 3
LEVELS = (1, 4, 16, 64, 256, 512)


def n_for(c):
    return min(1024, max(16, 4 * c))


def sweep_level(srv, c, rep, tag, prompt_len=512, out_len=256, keep=False):
    reqs = S.random_requests(n_for(c), prompt_len, out_len, seed=S.seed_for(tag, c, rep))
    r = S.run_load(srv, reqs, c, label=f"{tag} c={c} rep {rep}", keep_tokens=keep)
    print(S.line(r), "| preempt", r["metrics"].get("preemptions"), "| hit", round(r["metrics"].get("prefix_hit_rate", 0), 4),
          "| run max", r["gauges"].get("running_max"), "wait max", r["gauges"].get("waiting_max"), flush=True)
    return r


def slim(r):
    """Keep the summary, metrics, gauges, telemetry; drop the server block (stored once per step)."""
    return {k: v for k, v in r.items() if k != "server"}


def step_one():
    out = {"setup": "512 random tokens in, 256 out, eos ignored, one request at a time, 20 requests per repeat", "repeats": []}
    H = ["vllm:time_to_first_token_seconds", "vllm:request_queue_time_seconds", "vllm:request_prefill_time_seconds",
         "vllm:request_decode_time_seconds", "vllm:e2e_request_latency_seconds", "vllm:request_inference_time_seconds",
         "vllm:inter_token_latency_seconds"]
    with S.Server("vllm", M, tag="vllm_one", args=BASE, env={"VLLM_SERVER_DEV_MODE": "1"}) as srv:
        S.warmup(srv)
        for rep in range(REPEATS):
            m0 = S.metrics(srv.port)
            r = S.run_load(srv, S.random_requests(20, 512, 256, seed=S.seed_for("one", rep)), 1, label=f"one rep {rep}")
            r["phases"] = S.histograms("vllm", m0, S.metrics(srv.port), H)
            print(S.line(r), r["phases"], flush=True)
            out["repeats"].append(slim(r))
        # the same model through /v1/chat/completions with TEXT: the server applies the chat template, tokenizes and
        # detokenizes. Against the token-id requests of equal length, the difference is what those steps cost.
        chats = [json.loads(l) for l in open(os.path.join(HERE, "workloads", "chat.jsonl"))]
        tok = S.tokenizer(M)
        out["text"] = {"setup": "chat workload prompts as text through /v1/chat/completions, 128 tokens out, eos ignored, "
                                "one at a time, 20 per repeat; beside them the same prompts sent as token ids "
                                "(chat template applied by the client) to /v1/completions", "repeats": []}
        for rep in range(REPEATS):
            sub = chats[rep * 20:(rep + 1) * 20]
            text_reqs = [{"messages": [{"role": "user", "content": c["prompt"]}], "max_tokens": 128, "ignore_eos": True}
                         for c in sub]
            id_reqs = [{"prompt_ids": tok(tok.apply_chat_template([{"role": "user", "content": c["prompt"]}],
                                                                  add_generation_prompt=True, tokenize=False),
                                          add_special_tokens=False)["input_ids"], "max_tokens": 128, "ignore_eos": True}
                       for c in sub]
            S.reset_prefix_cache(srv)
            m0 = S.metrics(srv.port)
            rt = S.run_load(srv, text_reqs, 1, label=f"text rep {rep}")
            rt["phases"] = S.histograms("vllm", m0, S.metrics(srv.port), H)
            S.reset_prefix_cache(srv)
            m0 = S.metrics(srv.port)
            ri = S.run_load(srv, id_reqs, 1, label=f"ids rep {rep}")
            ri["phases"] = S.histograms("vllm", m0, S.metrics(srv.port), H)
            t0 = time.perf_counter()
            for c in sub:
                tok(tok.apply_chat_template([{"role": "user", "content": c["prompt"]}], add_generation_prompt=True,
                                            tokenize=False), add_special_tokens=False)
            client_tok_ms = (time.perf_counter() - t0) * 1e3 / len(sub)
            print("text", S.line(rt), "| ids", S.line(ri), "| client template+tokenize", round(client_tok_ms, 3), "ms", flush=True)
            out["text"]["repeats"].append({"text": slim(rt), "ids": slim(ri), "client_template_tokenize_ms": client_tok_ms})
        out["server"] = srv.describe()
    out["combined"] = S.combine(out["repeats"])
    S.save("vllm_one", out)


def step_sweep(tag="sweep", extra=(), levels=LEVELS, name=None, attention="auto"):
    out = {"setup": "random token prompts, 512 in, 256 out, eos ignored; n = 4 x users (16 to 1024); own seed per level and repeat",
           "levels": {}}
    with S.Server("vllm", M, tag=f"vllm_{tag}", args=BASE + list(extra), attention=attention) as srv:
        S.warmup(srv)
        for c in levels:
            reps = [slim(sweep_level(srv, c, rep, tag)) for rep in range(REPEATS)]
            out["levels"][str(c)] = {"repeats": reps, "combined": S.combine(reps)}
        out["server"] = srv.describe()
    S.save(name or f"vllm_{tag}", out)


def step_prefix():
    sp = json.load(open(os.path.join(HERE, "workloads", "shared_prompt.json")))
    tok = S.tokenizer(M)
    reqs_all = []
    for q in sp["questions"]:
        text = tok.apply_chat_template([{"role": "system", "content": sp["system"]}, {"role": "user", "content": q["prompt"]}],
                                       add_generation_prompt=True, tokenize=False)
        reqs_all.append({"prompt_ids": tok(text, add_special_tokens=False)["input_ids"], "max_tokens": 32, "ignore_eos": True})
    out = {"setup": "shared_prompt workload: 2,048-token system prompt + one question (chat template), 32 tokens out, eos ignored; "
                    "prefix cache emptied before each repeat", "runs": {}}
    for mode, extra in (("on", []), ("off", ["--no-enable-prefix-caching"])):
        with S.Server("vllm", M, tag=f"vllm_prefix_{mode}", args=BASE + extra, env={"VLLM_SERVER_DEV_MODE": "1"}) as srv:
            S.warmup(srv)
            for c, n in ((1, 20), (16, 128)):
                reps = []
                for rep in range(REPEATS):
                    if mode == "on":
                        S.reset_prefix_cache(srv)
                    start = (rep * 37 + c) % (len(reqs_all) - n)
                    r = S.run_load(srv, reqs_all[start:start + n], c, label=f"prefix {mode} c={c} rep {rep}")
                    print(mode, S.line(r), "hit", r["metrics"].get("prefix_hit_rate"), flush=True)
                    reps.append(slim(r))
                out["runs"][f"{mode}_c{c}"] = {"repeats": reps, "combined": S.combine(reps),
                                               "prompt_tokens_mean": statistics.fmean(len(x["prompt_ids"]) for x in reqs_all)}
            out["runs"][f"server_{mode}"] = srv.describe()
    S.save("vllm_prefix", out)


def step_chunk():
    chats = S.text_requests(os.path.join(HERE, "workloads", "chat.jsonl"), out_len=1024, ignore_eos=True)
    docs = S.text_requests(os.path.join(HERE, "workloads", "long_document.jsonl"), out_len=8, ignore_eos=True)
    out = {"setup": "16 users streaming chat answers (chat workload, 1,024 tokens each, eos ignored, 32 requests) while 4 "
                    "long documents (12,000-token document + request, 8 tokens out) are sent one after another from 5 s in",
           "runs": {}}
    for mode, extra in (("on", []), ("off", ["--no-enable-chunked-prefill", "--max-num-batched-tokens", "16384"])):
        with S.Server("vllm", M, tag=f"vllm_chunk_{mode}", args=BASE + ["--max-model-len", "16384"] + extra,
                      env={"VLLM_SERVER_DEV_MODE": "1"}) as srv:
            S.warmup(srv)
            reps = []
            for rep in range(REPEATS):
                S.reset_prefix_cache(srv)                  # documents repeat across repeats: start every repeat cold
                k = (rep * 32) % (len(chats) - 32)
                r = S.run_mixed(srv, [{"name": "chat", "reqs": chats[k:k + 32], "concurrency": 16},
                                      {"name": "docs", "reqs": docs[rep % 2 * 4: rep % 2 * 4 + 4], "concurrency": 1, "delay_s": 5}],
                                keep_tokens=(rep == 0))
                c, d = r["loads"]["chat"]["summary"], r["loads"]["docs"]["summary"]
                print(mode, "chat itl med/p99/max", round(c["itl_ms"]["median"], 1), round(c["itl_ms"]["p99"], 1),
                      round(c["itl_ms"]["max"], 1), "token gap max", round(c["token_gap_ms"]["max"], 1),
                      "| doc ttft med", round(d["ttft_ms"]["median"], 1), flush=True)
                if rep:
                    for ld in r["loads"].values():
                        ld.pop("requests", None)
                else:                                      # keep six chat streams' token times for the gaps figure
                    r["loads"]["chat"]["requests"] = r["loads"]["chat"]["requests"][:6]
                reps.append(slim(r))
            out["runs"][mode] = {"repeats": reps, "server": srv.describe()}
    S.save("vllm_chunk", out)


def step_backend():
    out = {"setup": "512 in, 256 out, eos ignored; 1 user (16 requests) and 256 users (1,024 requests)", "runs": {}}
    for be in ("auto", "TRITON_ATTN", "FLASHINFER", "FLASH_ATTN"):
        with S.Server("vllm", M, tag=f"vllm_be_{be}", args=BASE, attention=be) as srv:
            S.warmup(srv)
            for c in (1, 256):
                reps = [slim(sweep_level(srv, c, rep, f"be_{be}")) for rep in range(REPEATS)]
                out["runs"][f"{be}_c{c}"] = {"repeats": reps, "combined": S.combine(reps)}
            out["runs"][f"server_{be}"] = srv.describe()
    S.save("vllm_backend", out)


STEPS = {"one": step_one, "sweep": step_sweep,
         "cap512": lambda: step_sweep("cap512", ["--max-num-seqs", "512"], (512,)),
         "prefix": step_prefix, "chunk": step_chunk, "backend": step_backend}

if __name__ == "__main__":
    S.require_lock()
    for s in sys.argv[1:]:
        t = time.time()
        print(f"=== {s} {time.strftime('%H:%M:%S')}", flush=True)
        STEPS[s]()
        print(f"=== {s} done in {time.time() - t:.0f} s", flush=True)
