"""l3_vllm.py: lesson 3's own runs on the desk (vLLM 0.35.0, Qwen2.5-7B-Instruct, bf16, GPU 0, FlashAttention 2,
vLLM's default backend here; the world's harness serve_lib.py, unchanged). Rough timings.

  cd src/code; KB_SCRATCH=<scratch dir> sh ../../../src/world/gpu.sh inf-l3 <venv>/bin/python l3_vllm.py decode static

Steps (each writes ../runs/l3_<step>.json):
  decode  The decode step alone, against the batch. B requests sent at once (B = 1 to 256), each with a 32-token random
          prompt and exactly 512 output tokens (end-of-sequence ignored, greedy), so the B prompts are read in during the
          first few steps and every later step carries B decodes and nothing else. The median gap between two tokens of
          one stream (itl median) is the step time. 3 repeats per level, a fresh seed each. (~6 min)
  static  Static against continuous batching on the real engine, 64 users. 256 requests, 512 random prompt tokens each,
          output lengths drawn from 16 to 256 (seeded, end-of-sequence ignored). Static: four waves of 64; the next wave
          is sent only when the whole wave has finished (what a static batcher does: no request joins a running batch).
          Continuous: the same 256 lengths through 64 users, each sending its next request as soon as its last one ends.
          Different random prompt tokens per mode and repeat, so the prefix cache never hits. 3 repeats. (~3 min)
"""
import json, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world"))
sys.path.insert(0, WORLD)
import serve_lib as S

OUT = os.path.join(HERE, "..", "runs")
M = S.MODEL_7B
BASE = ["--gpu-memory-utilization", "0.9"]           # the desk's one deliberate setting (world README, "The engines")
REPEATS = 3
LEVELS = (1, 2, 4, 8, 16, 32, 64, 96, 128, 192, 256)


def keep(r):
    s = r["summary"]
    return {"label": r["label"], "concurrency": r["concurrency"],
            "summary": {k: s[k] for k in ("requests", "completed", "errors", "duration_s", "in_tokens", "out_tokens",
                                          "out_tok_s", "req_s", "ttft_ms", "tpot_ms", "itl_ms", "e2e_ms")},
            "metrics": r["metrics"], "gauges": r["gauges"],
            "telemetry": {k: v for k, v in (r.get("telemetry") or {}).items() if not isinstance(v, list)}}


def save(name, data):
    os.makedirs(OUT, exist_ok=True)
    data = {"name": name, "environment": S.environment()} | data
    s = json.dumps(data, indent=1, default=str)
    s = s.replace(os.path.expanduser("~"), "~")      # no home path in a committed file
    p = os.path.join(OUT, name + ".json")
    open(p, "w").write(s)
    print("saved", p, len(s) // 1024, "KiB", flush=True)


def describe(srv):
    d = srv.describe()
    return json.loads(json.dumps(d, default=str).replace(os.path.expanduser("~"), "~"))


def step_decode():
    out = {"setup": "B requests at once, 32 random prompt tokens, 512 output tokens (eos ignored, greedy); "
                    "step time = median gap between tokens of one stream", "levels": {}}
    with S.Server("vllm", M, tag="l3_decode", args=BASE) as srv:
        S.warmup(srv)
        for b in LEVELS:
            reps = []
            for rep in range(REPEATS):
                reqs = S.random_requests(b, 32, 512, seed=S.seed_for("l3decode", b, rep))
                r = S.run_load(srv, reqs, b, label=f"decode B={b} rep {rep}")
                print(S.line(r), "| run max", r["gauges"].get("running_max"), flush=True)
                reps.append(keep(r))
            out["levels"][str(b)] = {"repeats": reps}
        out["server"] = describe(srv)
    save("l3_decode", out)


def static_requests(mode, rep, n=256):
    lens = random.Random(S.seed_for("l3static_lens", rep)).choices(range(16, 257), k=n)
    rng = random.Random(S.seed_for("l3static", mode, rep))
    reqs = [{"prompt_ids": [rng.randrange(1000, 100000) for _ in range(512)], "max_tokens": L, "ignore_eos": True}
            for L in lens]
    return reqs, lens


def step_static(users=64):
    out = {"setup": f"{users} users; 256 requests, 512 random prompt tokens, output lengths 16 to 256 (seeded, the same "
                    "lengths in both modes), eos ignored; static = waves of 64, the next wave sent when the whole wave "
                    "has ended; continuous = closed loop of 64 users", "repeats": []}
    with S.Server("vllm", M, tag="l3_static", args=BASE) as srv:
        S.warmup(srv)
        for rep in range(REPEATS):
            row = {}
            reqs, lens = static_requests("static", rep)
            waves = [keep(S.run_load(srv, reqs[i:i + users], users, label=f"static wave {i // users} rep {rep}"))
                     for i in range(0, len(reqs), users)]
            dur = sum(w["summary"]["duration_s"] for w in waves)
            slots = sum(users * max(lens[i:i + users]) for i in range(0, len(lens), users))
            row["static"] = {"waves": waves, "duration_s": dur, "useful_tokens": sum(lens),
                             "useful_tok_s": sum(lens) / dur, "slot_waste": 1 - sum(lens) / slots,
                             "ttft_ms_median_within_wave": sorted(w["summary"]["ttft_ms"]["median"] for w in waves)}
            reqs, lens2 = static_requests("continuous", rep)
            assert lens2 == lens
            r = keep(S.run_load(srv, reqs, users, label=f"continuous rep {rep}"))
            row["continuous"] = {"run": r, "duration_s": r["summary"]["duration_s"], "useful_tokens": sum(lens),
                                 "useful_tok_s": sum(lens) / r["summary"]["duration_s"]}
            print(rep, "static", round(row["static"]["useful_tok_s"]), "tok/s waste", round(row["static"]["slot_waste"], 3),
                  "| continuous", round(row["continuous"]["useful_tok_s"]), "tok/s", flush=True)
            out["repeats"].append(row)
        out["server"] = describe(srv)
    save("l3_static", out)


if __name__ == "__main__":
    S.require_lock()
    for step in sys.argv[1:]:
        {"decode": step_decode, "static": step_static}[step]()
