"""l7_order.py: cache-aware queue order in SGLang 1.0.1, on the desk, with a scarce cache.

  KB_SCRATCH=~/kb_data/inference/scratch sh ../../src/world/gpu.sh inf-l7 ~/kb_data/inference/venv/bin/python code/l7_order.py

A burst: questions about 8 documents of 1,000 tokens (l7_traces.documents), all sent at once in a shuffled order,
16 answer tokens each; the cache has room for 6,000 tokens (SGLang --max-total-tokens 6000; vLLM
--num-gpu-blocks-override 95, 94 usable blocks of 64 = 6,016 tokens), so it holds about five documents' prompts at once.
  burst96   96 questions (12 per document), 3 repeats (3 shuffles), cache flushed before each
  burst192  192 questions (24 per document), 3 repeats: a waiting queue longer than 128 (SGLang's bounded LPM engages)
Servers: SGLang with --schedule-policy fcfs (the default), lpm, dfs-weight; vLLM 0.35.0 (first come, first served, its
only order without priorities) as the other engine's reference; and SGLang fcfs and lpm with the cache as started
(about 175,000 tokens: nothing is evicted) as the control, one repeat of burst96.
Per request: cached prompt tokens as each engine reports them, finish time; per run: the share of prompt tokens served
from the cache and the time from the first send to the last answer. Writes runs/l7_order.json. About 15 minutes.
"""
import time, urllib.request
import l7_lib as L
import l7_traces as T

S = L.S
SG_TIGHT = ["--enable-cache-report", "--max-total-tokens", "6000", "--context-length", "2048"]
SERVERS = [
    ("sgl_fcfs", "sglang", SG_TIGHT + ["--schedule-policy", "fcfs"], ("burst96", "burst192"), 3),
    ("sgl_lpm", "sglang", SG_TIGHT + ["--schedule-policy", "lpm"], ("burst96", "burst192"), 3),
    ("sgl_dfs", "sglang", SG_TIGHT + ["--schedule-policy", "dfs-weight"], ("burst96", "burst192"), 3),
    ("vllm", "vllm", ["--gpu-memory-utilization", "0.9", "--enable-prompt-tokens-details", "--num-gpu-blocks-override", "95",
                      "--max-model-len", "2048"], ("burst96", "burst192"), 3),
    ("sgl_fcfs_roomy", "sglang", ["--enable-cache-report", "--schedule-policy", "fcfs"], ("burst96",), 1),
    ("sgl_lpm_roomy", "sglang", ["--enable-cache-report", "--schedule-policy", "lpm"], ("burst96",), 1),
]
N = {"burst96": 96, "burst192": 192}


def flush(srv):
    path = "/flush_cache" if srv.engine == "sglang" else "/reset_prefix_cache"
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{srv.port}{path}", data=b"", method="POST")
        return urllib.request.urlopen(req, timeout=60).status
    except Exception as e:  # noqa: BLE001
        return repr(e)[:200]


def main():
    out = {"setup": __doc__.split("A burst")[1][:1200], "runs": {}}
    for name, eng, args, loads, reps in SERVERS:
        env = {"VLLM_SERVER_DEV_MODE": "1"} if eng == "vllm" else None
        with S.Server(eng, L.M, tag=f"l7_{name}", args=args, env=env) as srv:
            S.warmup(srv)
            for load in loads:
                res = []
                for rep in range(reps):
                    fl = flush(srv)
                    time.sleep(1)
                    reqs = T.documents(N[load], seed=100 + rep, max_tokens=16)
                    r = L.plain(srv, reqs, concurrency=len(reqs))
                    rr = r["requests"]
                    hit = sum(x.get("cached") or 0 for x in rr)
                    tot = sum(x.get("prompt_tokens") or 0 for x in rr)
                    r.update(flush=fl, cached_total=hit, prompt_total=tot, hit_share=hit / max(1, tot),
                             errors=[x["error"] for x in rr if x.get("error")][:5])
                    print(f"{name} {load} rep {rep}: hit {hit / max(1, tot):.4f} makespan {r['makespan_s']:.2f} s "
                          f"errors {len(r['errors'])} flush {fl}", flush=True)
                    r["fields"] = ["tag", "prompt_tokens", "cached", "done_ms"]
                    r["requests"] = [[x.get("tag"), x.get("prompt_tokens"), x.get("cached"), x.get("done_ms")] for x in rr]
                    res.append(r)
                out["runs"][f"{name}_{load}"] = {
                    "repeats": res,
                    "hit_share": S.med_spread([x["hit_share"] for x in res]),
                    "makespan_s": S.med_spread([x["makespan_s"] for x in res])}
            out["runs"][f"server_{name}"] = srv.describe()
    L.save("l7_order", out)


if __name__ == "__main__":
    S.require_lock()
    main()
