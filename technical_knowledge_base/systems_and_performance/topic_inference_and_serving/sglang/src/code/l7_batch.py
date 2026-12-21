"""l7_batch.py: one wave from idle, to count the closed loop's numbers by hand (Reading section 6).

  KB_SCRATCH=<scratch folder> sh ../../src/world/gpu.sh inf-l7 <world venv python> code/l7_batch.py

Servers as in l7_trade.py: vllm_fi (vLLM 0.35.0, FlashInfer) and sgl (SGLang 1.0.1 defaults, FlashInfer), GPU 0,
the 7B in bf16. Loads (512 random prompt tokens, 256 answer tokens, greedy, end of answer ignored), each sent all at once:
  n8   8 requests: one SGLang prefill batch of 4,096 tokens, so its first tokens time one batch
  n64  64 requests: one closed-loop wave, started from an idle server
3 repeats each. Per-stream first token, longest gap and gaps over 100 ms (l7_lib.gap_report).
Writes runs/l7_batch.json. About 4 minutes.
"""
import statistics as st
import l7_lib as L
import l7_trade as TR

S = L.S


def main():
    out = {"setup": __doc__.split("\n", 1)[1][:700], "runs": {}}
    for name in ("sgl", "vllm_fi"):
        cfg = TR.SERVERS[name]
        res = {}
        with S.Server(cfg["engine"], L.M, tag=f"l7b_{name}", args=cfg["args"], attention=cfg["attention"]) as srv:
            S.warmup(srv)
            for load, n in (("n8", 8), ("n64", 64)):
                reps = []
                for rep in range(3):
                    reqs = S.random_requests(n, 512, 256, seed=S.seed_for("l7batch", load, rep))
                    r = S.run_load(srv, reqs, n, count_mode="usage", keep_tokens=True, label=f"{name} {load} rep {rep}")
                    L.gap_report(r)
                    sts = r["streams"]
                    reps.append({"ttft_ms": sorted(x["ttft_ms"] for x in sts),
                                 "max_gap_ms": [x["max_gap_ms"] for x in sts],
                                 "max_gap_at": [x["max_gap_at"] for x in sts],
                                 "over100": [x["over100"] for x in sts],
                                 "summary": r["summary"]})
                    print(name, load, rep, "ttft med", round(st.median(x["ttft_ms"] for x in sts), 1),
                          "max gap med", round(st.median(x["max_gap_ms"] for x in sts), 1),
                          "over100/answer", round(sum(x["over100"] for x in sts) / n, 2), flush=True)
                res[load] = reps
            res["engine"] = srv.describe()["engine_version"]
        out["runs"][name] = res
    L.save("l7_batch", out)


if __name__ == "__main__":
    S.require_lock()
    main()
