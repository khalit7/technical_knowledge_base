"""l7_waves.py: the opening figure's streams. The 64-user closed loop of l7_trade.py (repeat 0's prompts and seed) on vLLM
with FlashInfer and on SGLang's defaults, keeping the token arrival times of the 12 requests sent first in the third wave
(send order 128 to 139), whose answers run in the loop's steady state rather than its start.
  KB_SCRATCH=~/kb_data/inference/scratch sh ../../src/world/gpu.sh inf-l7 ~/kb_data/inference/venv/bin/python code/l7_waves.py
Writes runs/l7_waves.json. About 4 minutes.
"""
import l7_lib as L
import l7_trade as TR

S = L.S


def main():
    out = {"setup": __doc__.split("\n", 1)[1][:500], "runs": {}}
    for name in ("vllm_fi", "sgl"):
        cfg = TR.SERVERS[name]
        with S.Server(cfg["engine"], L.M, tag=f"l7w_{name}", args=cfg["args"], attention=cfg["attention"]) as srv:
            S.warmup(srv)
            reqs = S.random_requests(256, 512, 256, seed=S.seed_for("l7trade", "c64", 0))
            r = S.run_load(srv, reqs, 64, keep_tokens=True, count_mode="usage", seed=S.seed_for("l7arr", "c64", 0),
                           label=f"{name} c64 waves")
            rq = sorted(r["requests"], key=lambda q: q["sent_ms"])
            keep = [{"sent_ms": q["sent_ms"], "chunks_ms": [c[0] for c in q["chunks_ms"]]} for q in rq[128:140]]
            L.gap_report(r)
            print(S.line(r), flush=True)
            out["runs"][name] = {"kept_streams": keep, "summary": r["summary"], "gap_report": r["gap_report"],
                                 "engine": srv.describe()["engine_version"]}
    L.save("l7_waves", out)


if __name__ == "__main__":
    S.require_lock()
    main()
