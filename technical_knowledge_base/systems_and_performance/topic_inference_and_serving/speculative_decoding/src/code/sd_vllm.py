"""sd_vllm.py: lesson 10's served measurements: vLLM 0.35.0 on the desk (Qwen2.5-7B-Instruct, bf16, GPU 0, FlashAttention 2),
with and without speculation. Timings rough.

  cd src; KB_SCRATCH=~/kb_data/inference/scratch sh ../../src/world/gpu.sh inf-l10 ~/kb_data/inference/venv/bin/python code/sd_vllm.py <config> [...]

Configurations (one server each; every server --gpu-memory-utilization 0.9 --generation-config vllm):
  plain                      no speculation
  ngram_k<k>                 n-gram lookup, matches of 2 to 4 tokens, k guesses a step
  eagle_k<k>                 the EAGLE-3 head thoughtworks/Qwen2.5-7B-Instruct-Eagle3, k guesses a step
  draft_k<k>                 the 0.5B as a draft model, its table padded to the 7B's length by sd_align.py
  sched                      the EAGLE-3 head with k = 4 up to 63 running requests and 0 from 64 (vLLM's batch-size schedule)
  plain_day, eagle_k4_day, ngram_k8_day, ngram_k16_day   repeats and controls run on 2026-12-22 by day, beside the k sweeps, on their three levels (other work on the CPU)
  refuse                     the 0.5B as published as the draft model: does vLLM start? (records the error)
Levels: the course's chat and edit workloads (chat template, greedy, stops at the end token, up to 256 tokens), closed loop.
1 user: 16 requests a repeat; U users: 4 U requests, the workload's prompts repeated as needed; 3 repeats, each with its own
order (seeded by workload, users and repeat, so every configuration serves the same requests in the same order).
The four main configurations run 1, 4, 16, 64 and 256 users; the others 1 user on both workloads (and 64 on chat).
Prefix cache reset before every repeat. exact_*: step `exact` (below).
  exact:<config>             20,000 answers of 5 tokens to one chat prompt at temperature 1, top-k 50, sent as 2,500 requests
                             with n = 8, unseeded; the counts of every answer (does speculation change what is sampled?)
"""
import collections, json, os, random, re, sys, time, urllib.request, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S
RUNS = os.path.join(HERE, "..", "runs")
ALIGNED = os.path.expanduser("~/kb_data/inference/l10/qwen05b_152064")
MAIN = ("plain", "ngram_k4", "eagle_k4", "draft_k4", "sched")
REPEATS = 3


def spec(cfg):
    if cfg == "plain":
        return []
    if cfg == "sched":
        c = {"method": "eagle3", "model": S.EAGLE3, "num_speculative_tokens": 4,
             "num_speculative_tokens_per_batch_size": [[1, 63, 4], [64, 256, 0]]}
    elif cfg == "refuse":
        c = {"method": "draft_model", "model": S.MODEL_05B, "num_speculative_tokens": 4}
    else:
        kind, k = cfg.split("_k")
        c = {"ngram": {"method": "ngram", "prompt_lookup_min": 2, "prompt_lookup_max": 4},
             "eagle": {"method": "eagle3", "model": S.EAGLE3},
             "draft": {"method": "draft_model", "model": ALIGNED}}[kind] | {"num_speculative_tokens": int(k)}
    return ["--speculative-config", json.dumps(c)]


def save(name, d):
    s = json.dumps({"name": name, "environment": S.environment()} | d, default=str, ensure_ascii=False).replace(os.path.expanduser("~"), "~")
    assert len(s) < 900_000, len(s)
    open(os.path.join(RUNS, f"sd_{name}.json"), "w").write(s)
    print("saved", name, len(s) // 1024, "KiB", flush=True)


def reqs_for(wl, users, rep):
    base = S.text_requests(os.path.join(WORLD, "workloads", f"{wl}.jsonl"), out_len=256)
    rng = random.Random(S.seed_for("l10", wl, users, rep))
    n, out = max(16, 4 * users), []
    while len(out) < n:
        b = list(base)
        rng.shuffle(b)
        out += b
    return out[:n]


def level(srv, cfg, wl, users):
    reps = []
    for rep in range(REPEATS):
        S.reset_prefix_cache(srv)
        la = os.getloadavg()[0]
        r = S.run_load(srv, reqs_for(wl, users, rep), users, label=f"{cfg} {wl} c={users} rep {rep}")
        print(S.line(r), "| tok/pass", r["metrics"].get("spec_tokens_per_step"), "| run max", r["gauges"].get("running_max"),
              "| preempt", r["metrics"].get("preemptions"), "| load", round(la, 1), round(os.getloadavg()[0], 1), flush=True)
        r["load_average_1min"] = [la, os.getloadavg()[0]]      # before and after the repeat (from 2026-12-22 08:00 on)
        reps.append({k: v for k, v in r.items() if k != "server"})
    m = {k: sum(x["metrics"].get(k) or 0 for x in reps) for k in ("spec_drafts", "spec_draft_tokens", "spec_accepted_tokens")}
    return {"repeats": reps, "combined": S.combine(reps), "spec": m}


def exact(srv, cfg):
    tok = S.tokenizer()
    ids = S.text_requests(os.path.join(WORLD, "workloads", "chat.jsonl"), n=3)[2]["prompt_ids"]

    def one(_):
        b = {"model": srv.model, "prompt": ids, "max_tokens": 5, "temperature": 1.0, "top_k": 50, "top_p": 1.0, "n": 8,
             "repetition_penalty": 1.0, "ignore_eos": True, "return_token_ids": True}
        q = urllib.request.Request(f"http://127.0.0.1:{srv.port}/v1/completions", data=json.dumps(b).encode(), headers={"Content-Type": "application/json"})
        return [tuple(c["token_ids"]) for c in json.loads(urllib.request.urlopen(q, timeout=300).read())["choices"]]
    a = S.metrics(srv.port)
    c = collections.Counter()
    with cf.ThreadPoolExecutor(16) as ex:
        for i, r in enumerate(ex.map(one, range(2500))):
            c.update(r)
            if i % 500 == 0:
                S.touch_lock()
    d = S.metrics_diff("vllm", a, S.metrics(srv.port))
    return {"prompt": tok.decode(ids)[-120:], "answers": sum(c.values()), "distinct": len(c), "metrics": d,
            "counts": [[list(k), v] for k, v in c.most_common(400)], "texts": [tok.decode(list(k)) for k, _ in c.most_common(12)]}


def main(cfg):
    ex = cfg.startswith("exact:")
    c = cfg.split(":")[-1]
    srv = S.Server("vllm", S.MODEL_7B, tag="l10_" + c, args=["--gpu-memory-utilization", "0.9"] + spec(c.replace("_again", "").replace("_day", "")),
                   env={"VLLM_SERVER_DEV_MODE": "1"})
    if c == "refuse":
        try:
            srv.__enter__()
            srv.__exit__()
            save("refuse", {"started": True})
        except RuntimeError:
            t = open(srv.log, errors="replace").read()
            save("refuse", {"started": False, "command": " ".join(srv.cmd), "errors": re.findall(r"Target and draft model should[^\n]*", t)[:2], "tail": srv.tail(12)})
        return
    out = {"config": c, "spec": spec(c.replace("_again", "").replace("_day", "")), "levels": {}}
    with srv:
        S.warmup(srv)
        if ex:
            out |= exact(srv, c)
        else:
            plan = [(w, u) for w in ("chat", "edit") for u in (1, 4, 16, 64, 256)] if c in MAIN else [("chat", 1), ("edit", 1), ("chat", 64)]
            if c == "sched":
                plan = [("chat", u) for u in (1, 16, 64, 256)]
            for wl, u in plan:
                out["levels"][f"{wl}_c{u}"] = level(srv, c, wl, u)
        out["server"] = srv.describe()
    save(("exact_" if ex else "vllm_") + c, out)


if __name__ == "__main__":
    S.require_lock()
    for c in sys.argv[1:]:
        t = time.time()
        print("===", c, time.strftime("%H:%M:%S"), flush=True)
        try:
            main(c)
        except Exception as e:
            print("FAILED", c, repr(e)[-1500:], flush=True)
        print("===", c, "done in", round(time.time() - t), "s", flush=True)
        time.sleep(3)
