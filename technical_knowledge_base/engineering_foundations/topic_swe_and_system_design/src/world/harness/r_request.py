"""Run (a): one request's latency split, and the throughput of the app on one pinned core.

On the core stack (the app v3 alone on core 14, one uvicorn worker, a pool of 10; Postgres 17.6 on cores 8 and 9; the stub):
  split      2,000 sequential reads on one keep-alive connection (after 200 warm-up): client total against the server's
             Server-Timing split (app code, database), the rest being network, HTTP framework and client
  pg_alone   the same query straight to Postgres from the host (asyncpg), 2,000 sequential
  send       10 messages sent one after another, each reply streamed (256 tokens from the stub at 35.1 ms + 9.73 ms/token):
             first token at the client, whole reply, and the server's split from the stream's last event
  closed     k6 closed loop, 8 and 64 users for 15 s: requests per second and latency (Little's law: users = rate x time)
Three repeats in one stack (each repeat re-runs every part). Output: runs/request.json."""
import asyncio
import json
import random
import time

import asyncpg
import httpx

import world as W

REPEATS = 3


def pg_alone(n=2000, warmup=200, seed=7):
    async def go():
        conn = await asyncpg.connect("postgresql://app:app@127.0.0.1:55432/app")
        rng, lat = random.Random(seed), []
        q = ("SELECT m.id, m.role, m.content, m.tokens, m.created_at FROM messages m JOIN conversations c "
             "ON c.id = m.conversation_id WHERE m.conversation_id = $1 AND c.user_id = $2 ORDER BY m.id DESC LIMIT $3")
        for k in range(n + warmup):
            c = rng.randint(1, 100_000)
            t = time.perf_counter()
            await conn.fetch(q, c, (c - 1) // 10 + 1, 20)
            if k >= warmup:
                lat.append((time.perf_counter() - t) * 1000)
        await conn.close()
        return W.summarize(lat)
    return asyncio.run(go())


def send(n=10, seed=3):
    rng, rows = random.Random(seed), []
    with httpx.Client(base_url=W.APP, timeout=60) as c:
        for _ in range(n):
            conv = rng.randint(1, 100_000)
            t0 = time.perf_counter()
            first, done = None, None
            with c.stream("POST", f"/v1/conversations/{conv}/messages", headers=W.auth((conv - 1) // 10 + 1),
                          json={"content": "How do I make this faster?"}) as r:
                assert r.status_code == 200, r.status_code
                for line in r.iter_lines():
                    if first is None and line.startswith('data: {"token"'):
                        first = (time.perf_counter() - t0) * 1000
                    if line.startswith("data: ") and '"timing"' in line:
                        done = json.loads(line[6:])
            rows.append({"client_first_token": first, "client_total": (time.perf_counter() - t0) * 1000,
                         "tokens": done["tokens"], **{"server_" + k: v for k, v in done["timing"].items()}})
    keys = [k for k in rows[0] if k != "tokens"]
    return {"n": n, "tokens": sorted({r["tokens"] for r in rows}), **{k: W.summarize([r[k] for r in rows]) for k in keys}}


def main():
    W.pin_client()
    reps = []
    with W.Lab("core") as lab:
        for rep in range(REPEATS):
            W.log("repeat", rep)
            r = {"split": W.run_sequential(2000, seed=11 + rep), "pg_alone": pg_alone(seed=7 + rep), "send": send(seed=3 + rep)}
            r["closed"] = {}
            for vus in (8, 64):
                s = W.k6(lab, "read.js", {"MODE": "closed", "VUS": vus, "DURATION": "15s"}, f"closed_{vus}")
                m = s["metrics"]
                r["closed"][str(vus)] = {"users": vus, "rps": round(m["http_reqs"]["rate"], 1),
                                         "latency_ms": {k: round(v, 3) for k, v in m["http_req_duration"].items()},
                                         "failed": m["http_req_failed"]["value"] if "value" in m["http_req_failed"] else m["http_req_failed"].get("rate")}
            reps.append(r)
            W.log(json.dumps({"split_total_p50": r["split"]["total"]["p50"], "db_p50": r["split"]["db"]["p50"],
                              "rps8": r["closed"]["8"]["rps"], "rps64": r["closed"]["64"]["rps"],
                              "first_token_p50": r["send"]["client_first_token"]["p50"]}))
        env = lab.env
    pick = lambda f: W.med_spread([f(r) for r in reps])
    summary = {
        "split_total_p50_ms": pick(lambda r: r["split"]["total"]["p50"]),
        "split_total_p99_ms": pick(lambda r: r["split"]["total"]["p99"]),
        "split_db_p50_ms": pick(lambda r: r["split"]["db"]["p50"]),
        "split_db_p99_ms": pick(lambda r: r["split"]["db"]["p99"]),
        "split_app_p50_ms": pick(lambda r: r["split"]["app"]["p50"]),
        "split_net_p50_ms": pick(lambda r: r["split"]["net_and_framework"]["p50"]),
        "pg_alone_p50_ms": pick(lambda r: r["pg_alone"]["p50"]),
        "send_first_token_p50_ms": pick(lambda r: r["send"]["client_first_token"]["p50"]),
        "send_total_p50_ms": pick(lambda r: r["send"]["client_total"]["p50"]),
        "send_server_db_p50_ms": pick(lambda r: r["send"]["server_db"]["p50"]),
        "send_server_model_p50_ms": pick(lambda r: r["send"]["server_model"]["p50"]),
        "closed8_rps": pick(lambda r: r["closed"]["8"]["rps"]),
        "closed8_p99_ms": pick(lambda r: r["closed"]["8"]["latency_ms"]["p(99)"]),
        "closed64_rps": pick(lambda r: r["closed"]["64"]["rps"]),
        "closed64_med_ms": pick(lambda r: r["closed"]["64"]["latency_ms"]["med"]),
        "closed64_avg_ms": pick(lambda r: r["closed"]["64"]["latency_ms"]["avg"]),
        "closed64_p99_ms": pick(lambda r: r["closed"]["64"]["latency_ms"]["p(99)"]),
    }
    W.write_run("request", {"setup": __doc__, "env": env, "repeats": reps, "summary": summary})


if __name__ == "__main__":
    main()
