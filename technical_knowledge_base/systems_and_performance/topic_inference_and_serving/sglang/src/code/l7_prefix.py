"""l7_prefix.py: the radix tree against hash blocks, on the real engines, on the same requests.

  KB_SCRATCH=~/kb_data/inference/scratch sh ../../src/world/gpu.sh inf-l7 ~/kb_data/inference/venv/bin/python code/l7_prefix.py

Requests one at a time (so only the cache differs, never the batch), each asking for 8 answer tokens; every request's
cached prompt tokens as the engine itself reports them (vLLM --enable-prompt-tokens-details, SGLang --enable-cache-report).
  roomy   the conversations trace (l7_traces.conversations: 64 requests), cache room as started (nothing evicted)
          on vLLM 0.35.0 (blocks of 64 tokens, its default here), vLLM with --block-size 16, and SGLang 1.0.1 (page size 1)
  tight   the documents trace (48 questions about 8 documents of 1,000 tokens, seeded order) with room for about 4,032
          tokens: vLLM --num-gpu-blocks-override 64 (63 usable blocks of 64) and SGLang --max-total-tokens 4032
Both engines on GPU 0, the 7B in bf16, attention as the desk runs each (FlashAttention 2, FlashInfer): the counts do not
depend on it. Writes runs/l7_prefix.json. About 8 minutes.
"""
import time
import l7_lib as L
import l7_traces as T

S = L.S
SERVERS = [
    ("vllm_roomy", "vllm", ["--gpu-memory-utilization", "0.9", "--enable-prompt-tokens-details"], "roomy"),
    ("vllm_b16_roomy", "vllm", ["--gpu-memory-utilization", "0.9", "--enable-prompt-tokens-details", "--block-size", "16"], "roomy"),
    ("sgl_roomy", "sglang", ["--enable-cache-report"], "roomy"),
    ("vllm_tight", "vllm", ["--gpu-memory-utilization", "0.9", "--enable-prompt-tokens-details",
                            "--num-gpu-blocks-override", "64", "--max-model-len", "2048"], "tight"),
    ("sgl_tight", "sglang", ["--enable-cache-report", "--max-total-tokens", "4032", "--context-length", "2048"], "tight"),
]


def main():
    out = {"setup": __doc__.split("Requests")[1][:900], "runs": {}}
    traces = {"roomy": T.conversations(), "tight": T.documents(48, seed=3)}
    for name, eng, args, tr in SERVERS:
        t = time.time()
        with S.Server(eng, L.M, tag=f"l7_{name}", args=args) as srv:
            S.warmup(srv)
            r = L.plain(srv, traces[tr], concurrency=1)
            r["server"] = srv.describe()
        reqs = r["requests"]
        hit = sum(x.get("cached") or 0 for x in reqs)
        tot = sum(x.get("prompt_tokens") or 0 for x in reqs)
        r["cached_total"], r["prompt_total"], r["trace"] = hit, tot, tr
        r["errors"] = [x["error"] for x in reqs if x.get("error")][:5]
        print(f"{name}: cached {hit} of {tot} ({hit / max(1, tot):.4f}); errors {len(r['errors'])}; {time.time() - t:.0f} s",
              flush=True)
        out["runs"][name] = r
    L.save("l7_prefix", out)


if __name__ == "__main__":
    S.require_lock()
    main()
