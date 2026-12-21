"""Lesson 1's runs (Building a backend API), on the course world's image and harness, CPU only.
  conc      one server written five ways (one at a time, threads, async, async with a blocking call, the blocking call
            moved to a thread) and four workers, each request waiting 100 ms on the model stub; open-loop Poisson load
  cpu       the same with pure-Python CPU work instead of a wait; closed loop; one process against four workers
  stream    the app v1's streamed reply (time to first byte, first token, last token) against a whole reply
  shutdown  SIGTERM while streamed replies are in flight: graceful, too long for the grace period, shell form, SIGKILL
  container the image's size and layers, start time to the first answer, memory
  capture   real exchanges with the app v1 (201, 422, 401, 404, 402, a stream)
  nagle     one near-empty request at a time: one process, --workers 2 and 4, with and without TCP_NODELAY (review round 1)
Worker runs set NODELAY=1 (conc_app.py sets TCP_NODELAY, which uvicorn --workers leaves off); variants named *_nagle do not.
The app container's open-file limit is 65,536 (lab.yaml); the first runs had Docker's 1,024 (out/*_r0_nofile1024.json).
Usage: python run_lab.py <part> [...]   (venv: the world's, ~/kb_data/swe/venv). Takes the docker lock (owner swe-l1),
always brings the stack down (-v) and releases the lock. Small JSON results in out/<part>.json."""
import asyncio
import json
import os
import random
import shlex
import socket
import statistics
import subprocess
import sys
import time

os.environ.setdefault("OWNER", "swe-l1")
os.environ.setdefault("KB_SCRATCH", os.path.expanduser("~/kb_data/swe/scratch"))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world", "harness"))
import world as W  # noqa: E402  (the course world's harness: lock, docker, summarize, med_spread, machine)

APP = "http://127.0.0.1:58180"
STUBURL = "http://127.0.0.1:58190"
OUT = os.path.join(HERE, "out")
REPEATS = int(os.environ.get("REPEATS", "3"))


def compose(args, env, check=True, timeout=600):
    envs = " ".join(f"{k}={shlex.quote(str(v))}" for k, v in env.items())
    return W.sh("sg docker -c " + shlex.quote(f"{envs} docker compose -p swe-l1 -f {HERE}/lab.yaml {args}"), check, timeout)


class Stack:
    """Start the lab stack with env, wait until path answers 200, always stop it (down -v)."""
    def __init__(self, env, ready="/healthz"):
        self.env, self.ready = env, ready

    def __enter__(self):
        compose("down -v --remove-orphans", self.env, check=False)
        t = time.perf_counter()
        compose("up -d --wait --wait-timeout 120", self.env)
        W.wait_until(lambda: _get(APP + self.ready) == 200, 60, 0.05, "app ready")
        self.up_s = round(time.perf_counter() - t, 2)
        self.cid = compose("ps -q app", self.env).strip()
        return self

    def __exit__(self, *e):
        compose("down -v --remove-orphans", self.env, check=False)
        return False

    def describe(self):
        out = {}
        for svc in ("app", "stub"):
            cid = compose(f"ps -q {svc}", self.env).strip()
            if not cid:
                continue
            d = json.loads(W.docker(f"inspect {cid}"))[0]
            hc = d["HostConfig"]
            out[svc] = {"image": d["Config"]["Image"], "image_id": d["Image"][:19], "cmd": d["Config"]["Cmd"],
                        "cpuset": hc.get("CpusetCpus"), "cpus": (hc.get("NanoCpus") or 0) / 1e9 or None,
                        "mem_mib": (hc.get("Memory") or 0) // 2 ** 20}
        return out


def _get(url):
    import urllib.request
    try:
        return urllib.request.urlopen(url, timeout=2).status
    except Exception:
        return None


def session(timeout=180):
    import aiohttp
    return aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0), timeout=aiohttp.ClientTimeout(total=timeout))


async def open_loop(path, rate, duration, seed):
    """Open loop: requests sent at Poisson times whatever the server does; latency from the scheduled time."""
    rng = random.Random(seed)
    rows = []
    async with session() as s:
        for _ in range(5):                                 # a few warm requests (connections, first imports)
            async with s.get(APP + path) as r:
                await r.read()

        async def one(t_sched):
            t_send = time.time()
            try:
                async with s.get(APP + path) as r:
                    j = await r.json()
                    st = r.status
            except Exception as e:
                j, st = {}, type(e).__name__
            rows.append({"t_sched": t_sched, "t_send": t_send, "t_done": time.time(), "status": st,
                         "t_start": j.get("t_start"), "t_end": j.get("t_end"), "pid": j.get("pid")})

        tasks, t0 = [], time.time() + 0.05
        t, end = t0, t0 + duration
        while True:
            t += rng.expovariate(rate)
            if t > end:
                break
            d = t - time.time()
            if d > 0:
                await asyncio.sleep(d)
            tasks.append(asyncio.create_task(one(t)))
        await asyncio.gather(*tasks)
    rows.sort(key=lambda r: r["t_sched"])
    return t0, rows


def summarize_open(t0, rows, duration):
    ok = [r for r in rows if r["status"] == 200]
    lat = [(r["t_done"] - r["t_sched"]) * 1000 for r in ok]
    wait = [(r["t_start"] - r["t_sched"]) * 1000 for r in ok if r["t_start"]]
    span = max(r["t_done"] for r in ok) - t0
    pids = {}
    for r in ok:
        pids[r["pid"]] = pids.get(r["pid"], 0) + 1
    return {"sent": len(rows), "ok": len(ok), "latency_ms": W.summarize(lat), "wait_ms": W.summarize(wait),
            "throughput_rps": round(len(ok) / span, 2), "span_s": round(span, 2), "offered_rps": round(len(rows) / duration, 2),
            "per_worker": sorted(pids.values(), reverse=True),
            "send_lag_ms": W.summarize([(r["t_send"] - r["t_sched"]) * 1000 for r in rows]),
            "first": [{"sched": round((r["t_sched"] - t0) * 1000, 1), "start": round((r["t_start"] - t0) * 1000, 1) if r["t_start"] else None,
                       "end": round((r["t_done"] - t0) * 1000, 1), "pid": r["pid"]} for r in rows[:16]]}


UV = "uvicorn conc_app:app --host 0.0.0.0 --port 8000 --log-level warning"
CONC = {  # name: (path, threads, workers); workers4_* run with TCP_NODELAY set (NODELAY=1), *_nagle without
    "one_at_a_time": ("/wait/def", 1, 1),
    "threads": ("/wait/def", 40, 1),
    "async": ("/wait/async", 40, 1),
    "async_blocking": ("/wait/blocking", 40, 1),
    "async_offload": ("/wait/offload", 40, 1),
    "workers4_one_at_a_time": ("/wait/def", 1, 4),
    "workers4_async": ("/wait/async", 40, 4),
    "workers4_async_nagle": ("/wait/async", 40, 4),
    "call_threads": ("/call/def", 40, 1),
    "call_async": ("/call/async", 40, 1),
}


def part_conc(only=None, rates=(50, 600), duration=10):
    res = {"setup": "each request: the handler waits 100 ms (asyncio.sleep or time.sleep, standing in for the model call; "
                    "the call_ variants make the real call to the model stub, set to answer in 100 ms, through httpx) "
                    "and returns; open-loop Poisson arrivals at the rate, 10 s (the call_ variants 5 s), latency from the scheduled arrival; "
                    "the server on cores 12 to 15 (cpuset, 1 GiB), the stub on 10 and 11, the generator (aiohttp) on 2 and 3; "
                    "3 repeats, a fresh stack each repeat", "variants": {}}
    W.pin_client()
    for name, (path, threads, workers) in CONC.items():
        if only and name not in only:
            continue
        for rate in rates:
            if rate > 100 and name in ("one_at_a_time", "async_blocking", "workers4_one_at_a_time", "workers4_async_nagle"):
                continue                       # these collapse at 50/s already; 600/s would take 20 minutes a repeat
            if rate < 100 and name.startswith("call_"):
                continue                       # the real call only at 600/s (the client-library aside)
            reps = []
            for k in range(REPEATS):
                env = {"APP_CMD": UV + (f" --workers {workers}" if workers > 1 else ""), "THREADS": threads,
                       "STUB_TTFT_MS": 100, "APP_CPUSET": "12,13,14,15", "NODELAY": 0 if name.endswith("_nagle") or workers == 1 else 1}
                with Stack(env) as st:
                    desc = st.describe()
                    t0, rows = asyncio.run(open_loop(path, rate, 5 if name.startswith("call_") else duration, seed=100 + k))
                    reps.append(summarize_open(t0, rows, 5 if name.startswith("call_") else duration))
                W.log(name, rate, k, reps[-1]["throughput_rps"], reps[-1]["latency_ms"].get("p50"), reps[-1]["latency_ms"].get("p99"))
            agg = {m: W.med_spread([r["latency_ms"][m] for r in reps]) for m in ("p50", "p99", "max")}
            agg["throughput_rps"] = W.med_spread([r["throughput_rps"] for r in reps])
            agg["wait_p50"] = W.med_spread([r["wait_ms"]["p50"] for r in reps])
            res["variants"][f"{name}@{rate}"] = {"path": path, "threads": threads, "workers": workers, "rate": rate,
                                                "containers": desc, "agg": agg, "repeats": reps}
    return res


async def closed_loop(path, users, duration, warm=2.0):
    lat, pids = [], {}
    async with session() as s:
        stop_warm = time.time() + warm
        end = stop_warm + duration

        async def user():
            while time.time() < end:
                t = time.time()
                async with s.get(APP + path) as r:
                    j = await r.json()
                if t >= stop_warm and r.status == 200:
                    lat.append((time.time() - t) * 1000)
                    pids[j["pid"]] = pids.get(j["pid"], 0) + 1
        await asyncio.gather(*[user() for _ in range(users)])
    return {"n": len(lat), "rps": round(len(lat) / duration, 1), "latency_ms": W.summarize(lat),
            "per_worker": sorted(pids.values(), reverse=True)}


CPU = {  # name: (path, workers, cpuset)
    "async_1proc": ("/cpu/async", 1, "12,13,14,15"),
    "threads_1proc": ("/cpu/def", 1, "12,13,14,15"),
    "workers4": ("/cpu/async", 4, "12,13,14,15"),
    "workers4_one_core": ("/cpu/async", 4, "14"),
    "workers4_nagle": ("/cpu/async", 4, "12,13,14,15"),
}


def part_cpu(only=None, users=32, duration=10):
    res = {"setup": "each request: fixed pure-Python work (a loop of WORK iterations) and no waiting; closed loop of 32 users, "
                    "2 s warm-up then 10 s measured; the server on the cores listed (cpuset, 1 GiB); 3 repeats", "variants": {}}
    W.pin_client()
    # the work per request alone: one request at a time on the async server
    for name, (path, workers, cpus) in CPU.items():
        if only and name not in only:
            continue
        reps = []
        for k in range(REPEATS):
            env = {"APP_CMD": UV + (f" --workers {workers}" if workers > 1 else ""), "APP_CPUSET": cpus,
                   "NODELAY": 0 if name.endswith("_nagle") or workers == 1 else 1}
            with Stack(env) as st:
                desc = st.describe()
                one = asyncio.run(closed_loop(path, 1, 3, 1))
                reps.append({"one_user": one, "loaded": asyncio.run(closed_loop(path, users, duration))})
            W.log(name, k, reps[-1]["one_user"]["latency_ms"]["p50"], reps[-1]["loaded"]["rps"])
        agg = {"rps": W.med_spread([r["loaded"]["rps"] for r in reps]),
               "p50": W.med_spread([r["loaded"]["latency_ms"]["p50"] for r in reps]),
               "p99": W.med_spread([r["loaded"]["latency_ms"]["p99"] for r in reps]),
               "alone_p50": W.med_spread([r["one_user"]["latency_ms"]["p50"] for r in reps])}
        res["variants"][name] = {"path": path, "workers": workers, "cpuset": cpus, "containers": desc, "agg": agg, "repeats": reps}
    return res


# ------------------------------------------------------------------ streaming: the app v1 against a whole reply
V1 = {"APP_DIR": "/srv/v1_memory", "APP_CMD": "uvicorn app:app --host 0.0.0.0 --port 8000 --log-level warning",
      "APP_CPUSET": "14"}


def v1_setup(base=APP, credits_user=None):
    import httpx
    with httpx.Client(base_url=base, timeout=30) as c:
        u = c.post("/v1/users", json={"name": "lesson one"}).json()
        h = {"Authorization": "Bearer " + u["token"]}
        cid = c.post("/v1/conversations", json={"title": "trip"}, headers=h).json()["id"]
    return h, cid


def stream_once(h, cid, max_tokens=256, content="Plan a weekend in Lisbon"):
    """One streamed message on a fresh connection: times of the response headers, the first token event, the done event."""
    import http.client
    t0 = time.perf_counter()
    c = http.client.HTTPConnection("127.0.0.1", 58180, timeout=120)
    c.request("POST", f"/v1/conversations/{cid}/messages", body=json.dumps({"content": content, "max_tokens": max_tokens}),
              headers={**h, "Content-Type": "application/json"})
    r = c.getresponse()
    t_head = time.perf_counter()
    first = done = None
    tokens = 0
    buf = b""
    err = None
    while True:
        try:
            chunk = r.read1(65536)
        except Exception as e:                 # the server went away mid-reply: keep what arrived
            err = type(e).__name__
            break
        if not chunk:
            break
        buf += chunk
        while b"\n\n" in buf:
            ev, buf = buf.split(b"\n\n", 1)
            if ev.startswith(b"data: "):
                tokens += 1
                if first is None:
                    first = time.perf_counter()
            elif ev.startswith(b"event: done"):
                done = time.perf_counter()
    c.close()
    ms = lambda t: round((t - t0) * 1000, 2) if t else None
    return {"status": r.status, "headers_ms": ms(t_head), "first_token_ms": ms(first), "done_ms": ms(done), "tokens": tokens,
            "end_ms": ms(time.perf_counter()), "error": err,
            "content_type": r.getheader("content-type"), "transfer_encoding": r.getheader("transfer-encoding")}


def whole_once(max_tokens=256):
    import http.client
    t0 = time.perf_counter()
    c = http.client.HTTPConnection("127.0.0.1", 58180, timeout=120)
    c.request("GET", f"/reply/whole?max_tokens={max_tokens}")
    r = c.getresponse()
    t_head = time.perf_counter()
    body = r.read()
    t_end = time.perf_counter()
    c.close()
    return {"status": r.status, "headers_ms": round((t_head - t0) * 1000, 2), "done_ms": round((t_end - t0) * 1000, 2),
            "bytes": len(body)}


def part_stream(only=None, n=10):
    res = {"setup": "the app v1 (app/v1_memory, data in memory) on core 14 and the model stub at its defaults (first token "
                    "35.1 ms, 9.73 ms per token) on cores 10 and 11; one message at a time, 256 tokens, a fresh connection each; "
                    "the whole-reply route is the lab app's /reply/whole on the same stub; 10 messages a repeat, 3 repeats"}
    reps_s, reps_w = [], []
    for k in range(REPEATS):
        with Stack(V1, ready="/openapi.json") as st:
            res["containers_v1"] = st.describe()
            h, cid = v1_setup()
            stream_once(h, cid, 8)
            reps_s.append([stream_once(h, cid) for _ in range(n)])
        with Stack({"APP_CPUSET": "14"}) as st:
            res["containers_whole"] = st.describe()
            whole_once(8)
            reps_w.append([whole_once() for _ in range(n)])
        W.log("stream", k, reps_s[-1][-1], reps_w[-1][-1])
    med = lambda rows, key: statistics.median(r[key] for r in rows)
    res["stream"] = {key: W.med_spread([med(r, key) for r in reps_s]) for key in ("headers_ms", "first_token_ms", "done_ms")}
    res["whole"] = {key: W.med_spread([med(r, key) for r in reps_w]) for key in ("headers_ms", "done_ms")}
    res["example_stream"], res["example_whole"] = reps_s[0][0], reps_w[0][0]
    res["repeats_stream"], res["repeats_whole"] = reps_s, reps_w
    return res


# ------------------------------------------------------------------ graceful shutdown on SIGTERM
SHUT = {  # name: (APP_CMD, max_tokens, how)
    "graceful": ("uvicorn app:app --host 0.0.0.0 --port 8000 --log-level info --timeout-graceful-shutdown 30", 256, "stop"),
    "graceful_long_replies": ("uvicorn app:app --host 0.0.0.0 --port 8000 --log-level info --timeout-graceful-shutdown 30", 2048, "stop"),
    "drain_bounded": ("uvicorn app:app --host 0.0.0.0 --port 8000 --log-level info --timeout-graceful-shutdown 5", 2048, "stop"),
    "shell_wrapper": ("sh -c 'echo starting; uvicorn app:app --host 0.0.0.0 --port 8000 --log-level info'", 256, "stop"),
    "shell_single": ("sh -c 'uvicorn app:app --host 0.0.0.0 --port 8000 --log-level info'", 256, "stop"),
    "sigkill": ("uvicorn app:app --host 0.0.0.0 --port 8000 --log-level info", 256, "kill"),
}


def part_shutdown(only=None, n_streams=4, t_signal=1.0, t_new=1.3):
    import threading
    res = {"setup": "the app v1 on core 14 behind Docker's port, the stub at its defaults; four streamed messages sent at 0 s "
                    "(256 tokens: about 2.5 s; 2,048 tokens: about 20 s), the signal at 1.0 s (docker stop: SIGTERM, then "
                    "SIGKILL after Docker's default 10 s; or docker kill: SIGKILL at once), a new message at 1.3 s; "
                    "3 repeats", "variants": {}}
    for name, (cmd, mt, how) in SHUT.items():
        if only and name not in only:
            continue
        reps = []
        for k in range(REPEATS):
            env = {**V1, "APP_CMD": cmd}
            with Stack(env, ready="/openapi.json") as st:
                pid1 = W.docker(f"exec {st.cid} cat /proc/1/cmdline", check=False).replace("\x00", " ").strip()
                h, cid = v1_setup()
                stream_once(h, cid, 4)
                t0 = time.perf_counter()
                results = [None] * n_streams
                def go(i):
                    try:
                        results[i] = stream_once(h, cid, mt)
                    except Exception as e:
                        results[i] = {"error": type(e).__name__, "at_ms": round((time.perf_counter() - t0) * 1000)}
                ths = [threading.Thread(target=go, args=(i,)) for i in range(n_streams)]
                for t in ths:
                    t.start()
                stop = {}
                def signal():
                    s = time.perf_counter()
                    stop["sent_ms"] = round((s - t0) * 1000)
                    W.docker(("stop " if how == "stop" else "kill ") + st.cid, check=False, timeout=120)
                    stop["returned_ms"] = round((time.perf_counter() - t0) * 1000)
                time.sleep(t_signal)
                sig = threading.Thread(target=signal)
                sig.start()
                time.sleep(t_new - t_signal)
                new = {}
                try:
                    r = stream_once(h, cid, 8)
                    new = {"status": r["status"], "tokens": r["tokens"], "done": r["done_ms"] is not None}
                except Exception as e:
                    new = {"error": type(e).__name__ + ": " + str(e)[:80]}
                new["at_ms"] = round((time.perf_counter() - t0) * 1000)
                for t in ths:
                    t.join(150)
                sig.join(150)
                insp = json.loads(W.docker(f"inspect {st.cid}"))[0]["State"]
                tail = [l for l in W.sh("sg docker -c " + shlex.quote(f"docker logs {st.cid} 2>&1"), check=False).splitlines()
                        if "Shutting down" in l or "Waiting" in l or "Cancel" in l or "Finished" in l or "exceeded" in l][:8]
                reps.append({"pid1": pid1, "streams": results, "signal": stop, "new_request": new,
                             "exit_code": insp.get("ExitCode"), "oom": insp.get("OOMKilled"), "log": tail})
            W.log(name, k, stop, [ (r or {}).get("tokens") for r in results], new, reps[-1]["exit_code"])
        res["variants"][name] = {"cmd": cmd, "max_tokens": mt, "how": how, "repeats": reps}
    return res


# ------------------------------------------------------------------ the container itself
def part_container(only=None):
    res = {}
    for img in ("swe-world-app:1", "python:3.12-slim"):
        res[img] = {"size_bytes": int(W.docker(f"image inspect -f '{{{{.Size}}}}' {img}").strip())}
    res["history"] = [l for l in W.docker("history --no-trunc --format '{{.Size}}\t{{.CreatedBy}}' swe-world-app:1").splitlines()][:20]
    starts = []
    # time from docker run to the app's first answer (the v1 app alone; it does not need the stub to start)
    for k in range(5):
        name = f"swe-l1-start{k}"
        W.docker(f"rm -f {name}", check=False)
        t = time.perf_counter()
        W.docker(f"run -d --name {name} --cpuset-cpus 14 -m 512m -p 127.0.0.1:58181:8000 -w /srv/v1_memory swe-world-app:1 "
                 "uvicorn app:app --host 0.0.0.0 --port 8000 --log-level warning")
        t_run = time.perf_counter()
        W.wait_until(lambda: _get("http://127.0.0.1:58181/openapi.json") == 200, 30, 0.01, "first answer")
        t_ans = time.perf_counter()
        mem = W.docker(f"stats --no-stream --format '{{{{.MemUsage}}}}' {name}").strip()
        W.docker(f"rm -f {name}", check=False)
        starts.append({"run_returned_ms": round((t_run - t) * 1000), "first_answer_ms": round((t_ans - t) * 1000), "mem": mem})
        W.log("start", starts[-1])
    res["starts"] = starts
    res["first_answer_ms"] = W.med_spread([s["first_answer_ms"] for s in starts])
    return res


# ------------------------------------------------------------------ real exchanges with the app v1
def part_capture(only=None):
    import httpx
    ex = []
    with Stack(V1, ready="/openapi.json") as st:
        res = {"containers": st.describe()}
        with httpx.Client(base_url=APP, timeout=30) as c:
            def rec(label, method, path, body=None, headers=None, raw=None):
                kw = {"headers": headers or {}}
                if raw is not None:
                    kw["content"] = raw
                    kw["headers"] = {**kw["headers"], "Content-Type": "application/json"}
                elif body is not None:
                    kw["json"] = body
                r = c.request(method, path, **kw)
                ex.append({"label": label, "method": method, "path": path, "body": body if raw is None else raw,
                           "auth": bool(headers), "status": r.status_code, "response": r.text[:600],
                           "content_type": r.headers.get("content-type")})
                return r
            u = rec("create a user", "POST", "/v1/users", {"name": "Khalid"}).json()
            h = {"Authorization": "Bearer " + u["token"]}
            cid = rec("create a conversation", "POST", "/v1/conversations", {"title": "Trip to Lisbon"}, h).json()["id"]
            rec("read its messages", "GET", f"/v1/conversations/{cid}/messages", None, h)
            rec("an empty name (validation)", "POST", "/v1/users", {"name": ""})
            rec("a wrong type (validation)", "POST", f"/v1/conversations/{cid}/messages", {"content": "hi", "max_tokens": "lots"}, h)
            rec("not JSON at all", "POST", "/v1/users", raw="{name: Khalid")
            rec("no token", "GET", f"/v1/conversations/{cid}/messages")
            rec("a forged token", "GET", f"/v1/conversations/{cid}/messages", None, {"Authorization": "Bearer " + u["token"][:-1] + ("0" if u["token"][-1] != "0" else "1")})
            u2 = c.post("/v1/users", json={"name": "Someone else"}).json()
            rec("someone else's conversation", "GET", f"/v1/conversations/{cid}/messages", None, {"Authorization": "Bearer " + u2["token"]})
            rec("a conversation that does not exist", "GET", "/v1/conversations/999/messages", None, h)
            rec("a route that does not exist", "GET", "/v1/conversation", None, h)
            rec("a method the route does not have", "DELETE", f"/v1/conversations/{cid}/messages", None, h)
            # spend all 100 credits with one-token replies, then one more
            for _ in range(100):
                c.post(f"/v1/conversations/{cid}/messages", json={"content": "hi", "max_tokens": 1}, headers=h).read()
            rec("the 101st message: no credits left", "POST", f"/v1/conversations/{cid}/messages", {"content": "one more"}, h)
        h2 = {"Authorization": "Bearer " + u2["token"]}
        with httpx.Client(base_url=APP, timeout=30) as c:
            cid2 = c.post("/v1/conversations", json={}, headers=h2).json()["id"]
            with c.stream("POST", f"/v1/conversations/{cid2}/messages", json={"content": "Plan a weekend in Lisbon", "max_tokens": 5}, headers=h2) as r:
                head = {"status": r.status_code, "content-type": r.headers.get("content-type"), "transfer-encoding": r.headers.get("transfer-encoding")}
                text = "".join(r.iter_text())
        res["stream"] = {**head, "text": text}
    res["exchanges"] = ex
    return res


# ------------------------------------------------------------------ is the whole server stuck? a health probe during the load
async def probed(path, rate, duration, seed, every=0.2):
    """The open loop of part conc, plus GET /healthz (an async route that does nothing) every 200 ms on its own connection."""
    probes = []
    async def probe():
        async with session() as s:
            end = time.time() + duration + 0.5
            while time.time() < end:
                t = time.time()
                try:
                    async with s.get(APP + "/healthz") as r:
                        await r.read()
                    probes.append(round((time.time() - t) * 1000, 2))
                except Exception as e:
                    probes.append(type(e).__name__)
                await asyncio.sleep(max(0.0, every - (time.time() - t)))
    pt = asyncio.create_task(probe())
    t0, rows = await open_loop(path, rate, duration, seed)
    await pt
    return t0, rows, probes


def part_probe(only=None, rate=50, duration=10):
    res = {"setup": "as part conc at 50 requests/s for 10 s, plus a health check (GET /healthz, an async route with no work) "
                    "every 200 ms on its own connection, timed from its send; 3 repeats", "variants": {}}
    W.pin_client()
    for name in ("one_at_a_time", "async_blocking", "async"):
        path, threads, workers = CONC[name]
        reps = []
        for k in range(REPEATS):
            env = {"APP_CMD": UV, "THREADS": threads, "APP_CPUSET": "12,13,14,15"}
            with Stack(env):
                t0, rows, probes = asyncio.run(probed(path, rate, duration, 200 + k))
            ok = [x for x in probes if isinstance(x, float)]
            reps.append({"load": summarize_open(t0, rows, duration), "health_ms": W.summarize(ok), "health_n": len(probes),
                         "series": probes})
            W.log("probe", name, k, reps[-1]["health_ms"].get("p50"), reps[-1]["health_ms"].get("max"))
        res["variants"][name] = {"health_p50": W.med_spread([r["health_ms"]["p50"] for r in reps]),
                                 "health_max": W.med_spread([r["health_ms"]["max"] for r in reps]),
                                 "throughput_rps": W.med_spread([r["load"]["throughput_rps"] for r in reps]), "repeats": reps}
    return res


# ------------------------------------------------------------------ the model stub driven directly (no app between)
def part_stubdirect(only=None, rate=600, duration=5):
    """Is the stub itself able to answer 600 calls a second at 100 ms? The generator posts straight to it."""
    import aiohttp
    W.pin_client()
    async def run(seed):
        rng = random.Random(seed)
        rows = []
        async with session() as s:
            async def one(ts):
                try:
                    async with s.post(STUBURL + "/v1/chat/completions", json={"model": "stub", "messages": [], "max_tokens": 1, "stream": False}) as r:
                        await r.read()
                        st = r.status
                except Exception as e:
                    st = type(e).__name__
                rows.append((st, ts, time.time()))
            tasks, t0 = [], time.time() + 0.05
            t, end = t0, t0 + duration
            while True:
                t += rng.expovariate(rate)
                if t > end:
                    break
                d = t - time.time()
                if d > 0:
                    await asyncio.sleep(d)
                tasks.append(asyncio.create_task(one(t)))
            await asyncio.gather(*tasks)
        ok = [r for r in rows if r[0] == 200]
        return {"sent": len(rows), "ok": len(ok), "latency_ms": W.summarize([(r[2] - r[1]) * 1000 for r in ok]),
                "throughput_rps": round(len(ok) / (max(r[2] for r in ok) - t0), 1)}
    reps = []
    for k in range(REPEATS):
        with Stack({"STUB_TTFT_MS": 100, "APP_CPUSET": "12,13,14,15"}):
            reps.append(asyncio.run(run(300 + k)))
        W.log("stubdirect", k, reps[-1]["throughput_rps"], reps[-1]["latency_ms"]["p50"], reps[-1]["latency_ms"]["p99"])
    return {"setup": "the generator (aiohttp) posts straight to the stub (cores 10 and 11, one uvicorn process, first token "
                     "100 ms, one token) at 600 requests/s, Poisson, 5 s; 3 repeats",
            "throughput_rps": W.med_spread([r["throughput_rps"] for r in reps]),
            "p50": W.med_spread([r["latency_ms"]["p50"] for r in reps]), "p99": W.med_spread([r["latency_ms"]["p99"] for r in reps]),
            "repeats": reps}


# ------------------------------------------------------------------ the thread pool's real capacity
def part_thrcap(only=None):
    """Threads at loads under and over 40 / 0.1 s = 400 a second: open loop at 300/s, and saturated closed loops."""
    W.pin_client()
    res = {"setup": "the threads server (plain def, 40 threads) and the async server, each request waiting 100 ms; open loop "
                    "at 300 requests/s for 10 s; closed loops of 40 and 200 users for 10 s after 2 s of warm-up; 3 repeats",
           "open300": {}, "closed": {}}
    for name in ("threads", "async"):
        path, threads, workers = CONC[name]
        env = {"APP_CMD": UV, "THREADS": threads, "APP_CPUSET": "12,13,14,15"}
        reps = []
        for k in range(REPEATS):
            with Stack(env):
                t0, rows = asyncio.run(open_loop(path, 300, 10, 400 + k))
            reps.append(summarize_open(t0, rows, 10))
            W.log("thrcap open300", name, k, reps[-1]["throughput_rps"], reps[-1]["latency_ms"]["p99"])
        res["open300"][name] = {"throughput_rps": W.med_spread([r["throughput_rps"] for r in reps]),
                                "p50": W.med_spread([r["latency_ms"]["p50"] for r in reps]),
                                "p99": W.med_spread([r["latency_ms"]["p99"] for r in reps]), "repeats": reps}
        for users in (40, 200):
            reps = []
            for k in range(REPEATS):
                with Stack(env):
                    reps.append(asyncio.run(closed_loop(path, users, 10)))
                W.log("thrcap closed", name, users, k, reps[-1]["rps"], reps[-1]["latency_ms"]["p50"])
            res["closed"][f"{name}@{users}"] = {"rps": W.med_spread([r["rps"] for r in reps]),
                                               "p50": W.med_spread([r["latency_ms"]["p50"] for r in reps]),
                                               "p99": W.med_spread([r["latency_ms"]["p99"] for r in reps]), "repeats": reps}
    return res


def write(part, data):
    data = {"part": part, "date": time.strftime("%Y-%m-%d %H:%M:%S"), "machine": W.machine(), "app_hash": W.app_hash(), **data}
    p = os.path.join(OUT, part + ".json")
    s = json.dumps(data, indent=1)
    assert len(s) < 900_000
    open(p, "w").write(s + "\n")
    W.log("wrote", p, len(s))


# ------------------------------------------------------------------ review round 1: the 40 ms of uvicorn --workers
NAGLE = {"one_process": (1, 0), "workers2": (2, 0), "workers2_nodelay": (2, 1), "workers4": (4, 0), "workers4_nodelay": (4, 1)}


def part_nagle(only=None, n_s=3):
    """One user, one kept-open connection, requests one after another with almost no work (WORK=1), for 3 s:
    the time of a near-empty request with one process, with --workers, and with --workers plus TCP_NODELAY."""
    res = {"setup": "the lab server's /cpu/async with WORK=1 (no real work); one closed-loop user on one kept-open connection, 3 s; "
                    "the server on cores 12 to 15; NODELAY=1 sets TCP_NODELAY on each worker's connections; 3 repeats", "variants": {}}
    W.pin_client()
    for name, (workers, nd) in NAGLE.items():
        if only and name not in only:
            continue
        reps = []
        for k in range(REPEATS):
            env = {"APP_CMD": UV + (f" --workers {workers}" if workers > 1 else ""), "WORK": 1, "NODELAY": nd}
            with Stack(env) as st:
                nofile = {svc: compose(f"exec -T {svc} sh -c 'ulimit -n'", env).strip() for svc in ("app", "stub")}
                reps.append(asyncio.run(closed_loop("/cpu/async", 1, n_s, 1)))
                reps[-1]["nofile"] = nofile
            W.log("nagle", name, k, reps[-1]["latency_ms"]["p50"])
        res["variants"][name] = {"workers": workers, "nodelay": nd, "p50": W.med_spread([r["latency_ms"]["p50"] for r in reps]),
                                 "p99": W.med_spread([r["latency_ms"]["p99"] for r in reps]), "repeats": reps}
    return res


PARTS = {"nagle": part_nagle, "conc": part_conc, "cpu": part_cpu, "stream": part_stream, "shutdown": part_shutdown,
         "container": part_container, "capture": part_capture, "probe": part_probe, "stubdirect": part_stubdirect, "thrcap": part_thrcap}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    parts = sys.argv[1:] or list(PARTS)
    W.lock("acquire")
    try:
        for p in parts:
            name, _, only = p.partition(":")
            data = PARTS[name](only.split(",") if only else None)
            write(name + (("_" + only.replace(",", "_")) if only else ""), data)
    finally:
        compose("down -v --remove-orphans", {}, check=False)
        W.lock("release")
