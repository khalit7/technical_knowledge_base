"""Run (f): failures injected with Toxiproxy between the app and Postgres (and the model), and the defences.

On the faults stack (the core stack with Toxiproxy 2.12.0 on core 13 in front of Postgres and of the stub; the app's
pool is 10 connections). Load: the world's open-loop generator, Poisson arrivals, 15 s per point after 2 s of warm-up.
Per repeat:
  slow_db    every database reply delayed by 30 +/- 30 ms (a latency toxic, uniform 0 to 60 ms per round trip), at
             40, 100 and 150 requests per second, under four policies on the read path:
               timeout        a 100 ms timeout per attempt, no retry
               retries        the same plus 3 retries (each retry is a new attempt with its own 100 ms)
               retries_budget the same, but retries only while the retry budget (10% of first attempts) allows
               breaker        the 100 ms timeout and a circuit breaker (opens after 5 failures in a row, for 2 s)
             success rate, latency of the successes, database attempts per request (the app's db_queries_total)
  blackhole  Postgres stops answering (a timeout toxic: data is held, never delivered), 20 requests per second for 10 s:
             a 500 ms timeout with 2 retries, against the same with the breaker
  model_hang the stub accepts each reply and never sends a token: a message with no model deadline, against one with a
             2 s first-token deadline (model_timeout_ms=2000); time to the answer and the credits after it
Before each point the toxics are removed, the app's breakers and budgets reset, and a plain read must succeed.
Three repeats. Output: runs/faults.json."""
import json
import time

import httpx

import world as W

REPEATS = 3
TOX = "http://127.0.0.1:58474"
POLICIES = {"timeout": "timeout_ms=100", "retries": "timeout_ms=100&retries=3",
            "retries_budget": "timeout_ms=100&retries=3&budget=1", "breaker": "timeout_ms=100&breaker=1"}
RATES = [40, 100, 150]


def clear():
    for p in ("pg", "model"):
        for t in httpx.get(f"{TOX}/proxies/{p}/toxics").json():
            httpx.delete(f"{TOX}/proxies/{p}/toxics/{t['name']}")
    httpx.post(W.APP + "/lab/reset")
    httpx.post("http://127.0.0.1:58090/admin/mode", json={"mode": "normal"})
    h = W.auth(1)
    W.wait_until(lambda: httpx.get(W.APP + "/v1/conversations/1/messages", headers=h, timeout=2).status_code == 200,
                 30, 0.2, "a healthy read")


def toxic(proxy, name, typ, attrs, stream="downstream"):
    r = httpx.post(f"{TOX}/proxies/{proxy}/toxics", json={"name": name, "type": typ, "stream": stream, "attributes": attrs})
    r.raise_for_status()


def point(rate, query, dur=15.0, seed=1):
    before = W.counters()
    p = W.run_open(rate, dur, "poisson", seed=seed, query=query, warmup=2.0, timeout=35.0)
    after = W.counters()
    d = W.delta(before, after, "")
    attempts = W.total(d, "db_queries_total", 'route="read"')
    reqs = W.total(d, "http_request_duration_seconds_count", 'route="read"')
    p["db_attempts"] = attempts
    p["db_attempts_per_request"] = round(attempts / reqs, 3) if reqs else None
    p["breaker_rejected"] = W.total(d, "breaker_rejected_total")
    p["retries_denied"] = W.total(d, "retries_denied_total")
    return p


def model_hang():
    out = {}
    httpx.post("http://127.0.0.1:58090/admin/mode", json={"mode": "hang"})
    cid, uid = 91, 10
    h = W.auth(uid)
    for name, q in (("no_deadline", ""), ("deadline_2s", "?model_timeout_ms=2000")):
        bal0 = httpx.get(W.APP + "/v1/me/credits", headers=h).json()["balance"]
        t = time.perf_counter()
        try:
            r = httpx.post(f"{W.APP}/v1/conversations/{cid}/messages{q}", headers=h, json={"content": "hi", "stream": False},
                           timeout=10.0)
            status = r.status_code
        except httpx.TimeoutException:
            status = "client gave up at 10 s"
        el = time.perf_counter() - t
        bal1 = httpx.get(W.APP + "/v1/me/credits", headers=h).json()["balance"]
        out[name] = {"status": status, "seconds": round(el, 3), "credits_before": bal0, "credits_after": bal1}
    httpx.post("http://127.0.0.1:58090/admin/mode", json={"mode": "normal"})
    return out


def main():
    W.pin_client()
    reps = []
    with W.Lab("faults") as lab:
        for rep in range(REPEATS):
            W.log("repeat", rep)
            r = {"slow_db": [], "blackhole": [], "model_hang": None}
            for rate in RATES:
                for name, q in POLICIES.items():
                    clear()
                    toxic("pg", "slow", "latency", {"latency": 30, "jitter": 30})
                    p = point(rate, q, seed=1000 * rep + rate)
                    p.update(policy=name, query=q)
                    r["slow_db"].append(p)
                    W.log(rate, name, "success", p["success"], "p50", p["latency_ms"].get("p50"), "p99",
                          p["latency_ms"].get("p99"), "attempts/req", p["db_attempts_per_request"])
            for name, q in (("timeout_retries", "timeout_ms=500&retries=2"), ("breaker", "timeout_ms=500&retries=2&breaker=1")):
                clear()
                toxic("pg", "hole", "timeout", {"timeout": 0})
                p = point(20, q, dur=10.0, seed=7 + rep)
                p.update(policy=name, query=q)
                r["blackhole"].append(p)
                W.log("blackhole", name, "success", p["success"], "codes", p["codes"], "p50", p["latency_all_ms"].get("p50"),
                      "max", p["latency_all_ms"].get("max"), "attempts/req", p["db_attempts_per_request"])
            clear()
            r["model_hang"] = model_hang()
            W.log("model hang", json.dumps(r["model_hang"]))
            clear()
            reps.append(r)
        env = lab.env
    pick = lambda f: W.med_spread([f(r) for r in reps])
    summary = {}
    for i, p0 in enumerate(reps[0]["slow_db"]):
        k = f"slow_{p0['rate']}_{p0['policy']}"
        summary[k + "_success"] = pick(lambda r: r["slow_db"][i]["success"])
        summary[k + "_p50_ms"] = pick(lambda r: r["slow_db"][i]["latency_ms"].get("p50"))
        summary[k + "_p99_ms"] = pick(lambda r: r["slow_db"][i]["latency_ms"].get("p99"))
        summary[k + "_attempts_per_request"] = pick(lambda r: r["slow_db"][i]["db_attempts_per_request"])
    for i, p0 in enumerate(reps[0]["blackhole"]):
        k = f"blackhole_{p0['policy']}"
        summary[k + "_success"] = pick(lambda r: r["blackhole"][i]["success"])
        summary[k + "_p50_ms"] = pick(lambda r: r["blackhole"][i]["latency_all_ms"].get("p50"))
        summary[k + "_max_ms"] = pick(lambda r: r["blackhole"][i]["latency_all_ms"].get("max"))
        summary[k + "_attempts_per_request"] = pick(lambda r: r["blackhole"][i]["db_attempts_per_request"])
    for name in ("no_deadline", "deadline_2s"):
        summary[f"model_hang_{name}_s"] = pick(lambda r: r["model_hang"][name]["seconds"])
    W.write_run("faults", {"setup": __doc__, "env": env, "repeats": reps, "summary": summary})


if __name__ == "__main__":
    main()
