"""q8_runs.py: lesson 8's measurements on the desk, one vLLM server per configuration (Reading sections 1 to 6).

  cd src; KB_SCRATCH=~/kb_data/inference/scratch sh ../../src/world/gpu.sh inf-l8 ~/kb_data/inference/venv/bin/python code/q8_runs.py <config> [...]

Every server: vLLM 0.35.0 with the desk's rebuilt kernels (venv_fast), GPU 0, --gpu-memory-utilization 0.9,
--generation-config vllm, every request greedy (temperature 0, top-p 1, top-k off, repetition penalty 1).
Configurations (model, weights, KV cache, attention backend):
  bf16        the desk: Qwen2.5-7B-Instruct bf16, KV bf16, FlashAttention 2          steps: long ppl eval eval2
  bf16_fi     the same with FlashInfer attention (the backend vLLM picks for an fp8 cache)  sweep long ppl eval
  kvfp8_fa2   bf16 weights, --kv-cache-dtype fp8, FlashAttention 2: does it start?    (start only)
  kvfp8_fi    bf16 weights, --kv-cache-dtype fp8, FlashInfer                         sweep long ppl eval
  fp8         --quantization fp8_per_tensor (weights cast to fp8 at load), KV bf16, FlashAttention 2  sweep long ppl eval
  awq         Qwen2.5-7B-Instruct-AWQ (int4, groups of 128), KV fp16, FlashAttention 2, vLLM's kernel choice (Marlin)
                                                                                     sweep long ppl eval
  awq_triton  the same checkpoint with --linear-backend triton (the Triton W4A16 kernel, the fallback a stock install
              on this driver is left with)                                           sweep ppl
  fp8_kvfp8   fp8 weights and an fp8 cache, FlashInfer                               sweep long
  bf16_sw     bf16, FlashAttention 2, the sweep again in this session: the control for fp8 and awq's sweeps   sweep
  fp8_fi      fp8 weights, bf16 cache, FlashInfer: the control for fp8_kvfp8 (one setting changed)       sweep long
  kvfp8_e5m2  an fp8 cache in e5m2 (5 exponent bits, 2 fraction bits, largest 57,344), FlashInfer    ppl eval
  kvfp8_skip  the e4m3 cache with layers 0 and 27 (the largest keys, q8_kmax.py) kept in bf16, FlashInfer  long ppl eval
  kvfp8_pth   --kv-cache-dtype fp8_per_token_head (a scale per token and head, computed as stored)      long ppl eval
  nvfp4       --quantization nvfp4_per_token (weights and activations in NVFP4, cast at load), FlashAttention 2: does
              the 4-bit float format of Blackwell's tensor cores run here, and how fast?   sweep ppl eval
Steps:
  sweep  512 random prompt tokens, 256 answer tokens, end-of-answer ignored, closed loop of 1, 16, 64, 256 users,
         requests = 4 x users (at least 16), a seed per level and repeat; 3 repeats (the world's protocol).
  long   64 users, 4,096 random prompt tokens and 256 answer tokens each, 128 requests per repeat; 3 repeats; preemptions,
         most requests running, KV cache use.
  ppl    perplexity and top-1 tokens on a fixed text: the world's 8 long documents (vLLM docs and oasst1 threads), cut
         into windows of 1,024 tokens (11 per document, 88 windows, 90,112 tokens), each sent alone as token ids to
         /v1/completions with prompt_logprobs=1, one request at a time; the per-position numbers go to
         ~/kb_data/inference/l8/<config>_ppl.npz, the summary to the run file.
  eval   the edit task (160 prompts of the world's edit workload, greedy, answer compared word by word with the text
         the typos were seeded into, inputs/edit_truth.jsonl) and 300 three-digit multiplications (inputs/arith.jsonl),
         16 users at a time; answers kept in ~/kb_data/inference/l8/<config>_eval.json. eval2: the same again (the
         noise of batch order).
Writes runs/q8_<config>.json. About 10 to 15 minutes a configuration.
"""
import json, os, re, sys, time, urllib.request, difflib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.abspath(os.path.join(SRC, "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S
S.RUNS = os.path.join(SRC, "runs")
BIG = os.path.join(S.DATA, "l8")
os.makedirs(BIG, exist_ok=True)

BASE = ["--gpu-memory-utilization", "0.9"]
M, AWQ = S.MODEL_7B, S.MODEL_AWQ
CONFIGS = {
    "bf16": (M, BASE, "FLASH_ATTN", ["long", "ppl", "eval", "eval2"]),
    "bf16_fi": (M, BASE, "FLASHINFER", ["sweep", "long", "ppl", "eval"]),
    "kvfp8_fa2": (M, BASE + ["--kv-cache-dtype", "fp8"], "FLASH_ATTN", []),
    "kvfp8_fi": (M, BASE + ["--kv-cache-dtype", "fp8"], "FLASHINFER", ["sweep", "long", "ppl", "eval"]),
    "fp8": (M, BASE + ["--quantization", "fp8_per_tensor"], "FLASH_ATTN", ["sweep", "long", "ppl", "eval"]),
    "awq": (AWQ, BASE, "FLASH_ATTN", ["sweep", "long", "ppl", "eval"]),
    "awq_triton": (AWQ, BASE + ["--linear-backend", "triton"], "FLASH_ATTN", ["sweep", "ppl"]),
    "fp8_kvfp8": (M, BASE + ["--quantization", "fp8_per_tensor", "--kv-cache-dtype", "fp8"], "FLASHINFER", ["sweep", "long"]),
    "bf16_sw": (M, BASE, "FLASH_ATTN", ["sweep"]),
    "fp8_fi": (M, BASE + ["--quantization", "fp8_per_tensor"], "FLASHINFER", ["sweep", "long"]),
    "kvfp8_e5m2": (M, BASE + ["--kv-cache-dtype", "fp8_e5m2"], "FLASHINFER", ["ppl", "eval"]),
    "kvfp8_skip": (M, BASE + ["--kv-cache-dtype", "fp8", "--kv-cache-dtype-skip-layers", "0", "27"], "FLASHINFER",
                   ["long", "ppl", "eval"]),
    "kvfp8_pth": (M, BASE + ["--kv-cache-dtype", "fp8_per_token_head"], "FLASHINFER", ["long", "ppl", "eval"]),
    "nvfp4": (M, BASE + ["--quantization", "nvfp4_per_token"], "FLASH_ATTN", ["sweep", "ppl", "eval"]),
}
REPEATS = 3


def n_for(c):
    return min(1024, max(16, 4 * c))


def slim(r):
    return {k: v for k, v in r.items() if k != "server"}


def level(srv, cfg, c, rep, prompt_len=512, out_len=256, n=None, tag="sweep"):
    reqs = S.random_requests(n or n_for(c), prompt_len, out_len, seed=S.seed_for("l8", tag, cfg, c, rep))
    r = S.run_load(srv, reqs, c, label=f"{cfg} {tag} c={c} rep {rep}")
    print(S.line(r), "| preempt", r["metrics"].get("preemptions"), "| run max", r["gauges"].get("running_max"),
          "| kv max", r["gauges"].get("kv_usage_max"), flush=True)
    return slim(r)


def step_sweep(srv, cfg, out):
    out["sweep"] = {}
    for c in (1, 16, 64, 256):
        reps = [level(srv, cfg, c, rep) for rep in range(REPEATS)]
        out["sweep"][str(c)] = {"repeats": reps, "combined": S.combine(reps)}


def step_long(srv, cfg, out):
    reps = [level(srv, cfg, 64, rep, prompt_len=4096, out_len=256, n=128, tag="long") for rep in range(REPEATS)]
    out["long"] = {"setup": "64 users, 4,096 random prompt tokens, 256 answer tokens, 128 requests per repeat",
                   "repeats": reps, "combined": S.combine(reps)}


def post(srv, path, body, timeout=600):
    req = urllib.request.Request(f"http://127.0.0.1:{srv.port}{path}", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def windows():
    tok = S.tokenizer(M)
    docs = [json.loads(l)["prompt"] for l in open(os.path.join(WORLD, "workloads", "long_document.jsonl"))]
    out = []
    for d in docs:
        ids = tok(d, add_special_tokens=False)["input_ids"]
        for k in range(11):
            w = ids[k * 1024:(k + 1) * 1024]
            if len(w) == 1024:
                out.append(w)
    return out


def step_ppl(srv, cfg, out):
    S.touch_lock()
    W = windows()
    lp, top1, same = [], [], []
    t0 = time.time()
    for i, w in enumerate(W):
        r = post(srv, "/v1/completions", {"model": srv.model, "prompt": w, "max_tokens": 1, "temperature": 0,
                                           "prompt_logprobs": 1})
        pl = r["choices"][0]["prompt_logprobs"]
        for pos in range(1, len(w)):
            d = pl[pos]
            lp.append(d[str(w[pos])]["logprob"])
            t1 = [int(k) for k, v in d.items() if v.get("rank") == 1]
            top1.append(t1[0] if t1 else -1)
        if i % 20 == 0:
            S.touch_lock()
    lp, top1 = np.array(lp, dtype=np.float64), np.array(top1, dtype=np.int64)
    np.savez_compressed(os.path.join(BIG, f"{cfg}_ppl.npz"), logprob=lp, top1=top1)
    out["ppl"] = {"windows": len(W), "window_tokens": 1024, "scored_tokens": int(lp.size),
                  "mean_nll": float(-lp.mean()), "ppl": float(np.exp(-lp.mean())), "seconds": round(time.time() - t0, 1)}
    print(cfg, "ppl", out["ppl"], flush=True)


def chat_ids(text):
    tok = S.tokenizer(M)
    return tok(tok.apply_chat_template([{"role": "user", "content": text}], add_generation_prompt=True, tokenize=False),
               add_special_tokens=False)["input_ids"]


def gen_all(srv, prompts, max_tokens, users=16):
    """Greedy answers, `users` requests in flight (threads), as text."""
    import concurrent.futures as cf
    def one(ids):
        r = post(srv, "/v1/completions", {"model": srv.model, "prompt": ids, "max_tokens": max_tokens, "temperature": 0,
                                           "top_p": 1.0, "top_k": -1, "repetition_penalty": 1.0})
        return r["choices"][0]["text"], r["choices"][0].get("finish_reason")
    with cf.ThreadPoolExecutor(users) as ex:
        return list(ex.map(one, prompts))


def words_diff(a, b):
    """Word-level edit operations turning a into b (difflib opcodes), and the word count of b."""
    aw, bw = a.split(), b.split()
    sm = difflib.SequenceMatcher(a=aw, b=bw, autojunk=False)
    ops = sum(max(i2 - i1, j2 - j1) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal")
    return ops, len(bw)


def step_eval(srv, cfg, out, key="eval"):
    S.touch_lock()
    edit = [json.loads(l) for l in open(os.path.join(WORLD, "workloads", "edit.jsonl"))]
    truth = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(SRC, "inputs", "edit_truth.jsonl"))}
    tok = S.tokenizer(M)
    prompts = [chat_ids(e["prompt"]) for e in edit]
    t0 = time.time()
    ans = gen_all(srv, prompts, max_tokens=1024)
    S.touch_lock()
    ops = words = exact = before_ops = 0
    for e, (txt, fin) in zip(edit, ans):
        tr = truth[e["id"]]["truth"]
        o, n = words_diff(txt.strip(), tr)
        ops += o
        words += n
        exact += txt.strip() == tr.strip()
        before_ops += words_diff(e["prompt"].split("\n\n", 1)[1], tr)[0]
    ar = [json.loads(l) for l in open(os.path.join(SRC, "inputs", "arith.jsonl"))]
    aans = gen_all(srv, [chat_ids(a["prompt"]) for a in ar], max_tokens=24)
    right = 0
    for a, (txt, fin) in zip(ar, aans):
        m = re.search(r"-?\d[\d,]*", txt.replace("\u202f", "").replace(" ", ""))
        right += bool(m) and int(m.group(0).replace(",", "")) == a["answer"]
    json.dump({"edit": [t for t, _ in ans], "arith": [t for t, _ in aans]}, open(os.path.join(BIG, f"{cfg}_{key}.json"), "w"))
    out[key] = {"edit_prompts": len(edit), "edit_words": words, "edit_word_ops": ops,
                "edit_diff_per_100_words": 100 * ops / words, "edit_exact": exact,
                "edit_prompt_diff_per_100_words": 100 * before_ops / words, "edit_typos": sum(t["typos"] for t in truth.values()),
                "arith_n": len(ar), "arith_right": right, "arith_acc": right / len(ar), "seconds": round(time.time() - t0, 1)}
    print(cfg, key, out[key], flush=True)


def try_start(cfg, model, args, att):
    srv = S.Server("vllm", model, tag=f"l8_{cfg}", args=args, attention=att, max_wait=300)
    try:
        srv.__enter__()
        return srv, {"started": True, "ready_s": round(srv.ready_s, 1)}
    except RuntimeError as e:
        txt = open(srv.log, errors="replace").read()
        errs = [l.strip()[-500:] for l in txt.splitlines() if ("Error" in l or "error" in l or "not support" in l)
                and "File " not in l][-8:]
        return None, {"started": False, "errors": errs, "exception": str(e)[-800:]}


def run(cfg):
    model, args, att, steps = CONFIGS[cfg]
    out = {"config": cfg, "model": model, "args": args, "attention": att, "steps": steps, "doc": __doc__[:2500]}
    srv, info = try_start(cfg, model, args, att)
    out["start"] = info
    if srv:
        try:
            S.warmup(srv)
            for st in steps:
                t = time.time()
                if st == "sweep":
                    step_sweep(srv, cfg, out)
                elif st == "long":
                    step_long(srv, cfg, out)
                elif st == "ppl":
                    step_ppl(srv, cfg, out)
                elif st in ("eval", "eval2"):
                    step_eval(srv, cfg, out, st)
                print(f"--- {cfg} {st} {time.time() - t:.0f} s", flush=True)
        finally:
            srv.__exit__()
            out["server"] = srv.describe()
    else:
        out["server"] = {"from_log": S.parse_log("vllm", srv_log(cfg))}
    S.save(f"q8_{cfg}", out)


def srv_log(cfg):
    return os.path.join(S.LOGS, f"srv_l8_{cfg}.log")


if __name__ == "__main__":
    S.require_lock()
    for c in sys.argv[1:]:
        t = time.time()
        print(f"=== {c} {time.strftime('%H:%M:%S')}", flush=True)
        try:
            run(c)
        except Exception as e:
            import traceback; traceback.print_exc()
            print("FAILED", c, e, flush=True)
        print(f"=== {c} done in {time.time() - t:.0f} s", flush=True)
