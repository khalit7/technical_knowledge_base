"""Run (g): observability. The cost of tracing, a p99 from Prometheus, and what one trace shows.

On the observe stack (the core stack plus Prometheus v3.6.0 scraping the app every 2 s on core 6, and Jaeger 2.10.0 on
core 7 receiving the app's OpenTelemetry spans over OTLP/HTTP; batch export). Per repeat, the stack is started twice:
  off        tracing off (no OTLP endpoint): 2,000 sequential reads, the latency split as in run (a)
  on         tracing on, every request traced: the same 2,000 reads; then
  trace      Jaeger's API: the spans of read requests (names, durations, database statements)
  promql     2 s of quiet, then Poisson load at 150 per second for 20 s with 3 ms of work per request (burn_ms=3);
             at the end, Prometheus' estimate of the p99 over the last 15 s,
               histogram_quantile(0.99, sum by (le) (rate(http_request_duration_seconds_bucket{route="read"}[15s])))
             beside the p99 of the server's own times for the same requests (Server-Timing, from the client)
Three repeats. Output: runs/observe.json."""
import json
import time

import httpx

import world as W

REPEATS = 3
PROM = "http://127.0.0.1:59090"
JAEGER = "http://127.0.0.1:56686"
P99 = 'histogram_quantile(0.99, sum by (le) (rate(http_request_duration_seconds_bucket{route="read"}[15s])))'
RATE = 'sum(rate(http_request_duration_seconds_count{route="read"}[15s]))'


def prom(q):
    r = httpx.get(PROM + "/api/v1/query", params={"query": q}, timeout=10).json()
    res = r["data"]["result"]
    return float(res[0]["value"][1]) if res else None


def traces():
    W.wait_until(lambda: httpx.get(JAEGER + "/api/services", timeout=5).json().get("data"), 30, 0.5, "jaeger has services")
    data = httpx.get(JAEGER + "/api/traces", params={"service": "chat-app", "limit": 50, "lookback": "1h"}, timeout=20).json()["data"]
    reads = []
    for t in data:
        spans = t["spans"]
        root = min(spans, key=lambda s: s["startTime"])
        if "/messages" not in root["operationName"] or not root["operationName"].startswith("GET"):
            continue
        kids = []
        for s in sorted(spans, key=lambda s: s["startTime"]):
            tags = {x["key"]: x["value"] for x in s.get("tags", [])}
            kids.append({"name": s["operationName"], "us": s["duration"], "start_us": s["startTime"] - root["startTime"],
                         "statement": (tags.get("db.statement") or "")[:160]})
        reads.append({"root_us": root["duration"], "spans": kids})
    db = [s for r in reads for s in r["spans"] if s["statement"]]
    per_request = sorted({sum(1 for s in r["spans"] if s["statement"]) for r in reads})
    return {"read_traces": len(reads), "example": reads[0] if reads else None,
            "db_spans_per_read": per_request,
            "statements": sorted({s["statement"].split("\n")[0][:80] for s in db})}


def promql(seed):
    time.sleep(2)
    p = W.run_open(150, 20.0, "poisson", seed=seed, query="burn_ms=3", warmup=0.0)
    time.sleep(2.5)  # one more scrape (every 2 s) so the last requests are in Prometheus
    return {"prom_p99_s": prom(P99), "prom_rate": prom(RATE), "client_server_p99_ms": p["server_ms"].get("p99"),
            "client_latency_p99_ms": p["latency_ms"].get("p99"), "sent": p["sent"]}


def main():
    W.pin_client()
    reps = []
    env = {}
    for rep in range(REPEATS):
        W.log("repeat", rep)
        r = {}
        with W.Lab("observe", env={"APP_OTEL_ENDPOINT": ""}) as lab:
            env["off"] = lab.env
            r["off"] = W.run_sequential(2000, seed=31 + rep)
        with W.Lab("observe") as lab:
            env["on"] = lab.env
            r["on"] = W.run_sequential(2000, seed=31 + rep)
            time.sleep(6)  # the batch span processor exports every 5 s
            r["trace"] = traces()
            r["promql"] = promql(41 + rep)
        reps.append(r)
        W.log(json.dumps({"off_p50": r["off"]["total"]["p50"], "off_p99": r["off"]["total"]["p99"],
                          "on_p50": r["on"]["total"]["p50"], "on_p99": r["on"]["total"]["p99"],
                          "db_spans": r["trace"]["db_spans_per_read"], "promql": r["promql"]}))
    pick = lambda f: W.med_spread([f(r) for r in reps])
    summary = {"off_p50_ms": pick(lambda r: r["off"]["total"]["p50"]), "off_p99_ms": pick(lambda r: r["off"]["total"]["p99"]),
               "on_p50_ms": pick(lambda r: r["on"]["total"]["p50"]), "on_p99_ms": pick(lambda r: r["on"]["total"]["p99"]),
               "prom_p99_ms": pick(lambda r: r["promql"]["prom_p99_s"] * 1000 if r["promql"]["prom_p99_s"] is not None else None),
               "server_p99_ms": pick(lambda r: r["promql"]["client_server_p99_ms"]),
               "prom_rate": pick(lambda r: r["promql"]["prom_rate"]),
               "db_spans_per_read": [r["trace"]["db_spans_per_read"] for r in reps]}
    W.write_run("observe", {"setup": __doc__, "env": env, "repeats": reps, "summary": summary})


if __name__ == "__main__":
    main()
