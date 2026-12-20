"""The world's measurement harness (world README, "The harness"). Every canonical run script imports it.

  Lab(stack)            context manager: take the docker lock, start a stack (compose up --wait), record what runs
                        (images and digests, CPU caps and pinning, memory caps), always stop it (down -v) and release
  run_open(...)         open-loop load: Poisson or evenly spaced arrivals at a rate; latency measured from each request's
                        SCHEDULED arrival time, so a slow server cannot hide its queue (no coordinated omission)
  run_closed(...)       closed-loop load: a fixed number of users, each sending its next request when the last returns
  run_sequential(...)   one request at a time (the latency split)
  counters(url)         Prometheus text from /metrics as {series: value}; diff two snapshots with delta()
  summarize(xs)         count, mean, p50, p90, p99, p999, max (percentiles: numpy's linear interpolation)
  write_run(name, d)    runs/<name>.json with the environment recorded (machine, docker, app hash, git-free)

Rules (resource-safety.md): CPU only, never a GPU; one heavy lab at a time under the lock named docker; every stack
stopped with down -v; bounded waits only. The harness process pins itself to cores 2 and 3, away from the app (14),
Postgres (8, 9), the stub (10) and their SMT siblings."""
import asyncio
import hashlib
import json
import os
import platform
import random
import re
import shlex
import subprocess
import sys
import time
from contextlib import contextmanager

import httpx
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.dirname(HERE)
RUNS = os.path.join(WORLD, "runs")
STACKS = os.path.join(WORLD, "stacks")
BIG = os.path.expanduser("~/kb_data/swe/world_big")
LOCK = os.path.expanduser("~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh")
os.environ.setdefault("KB_SCRATCH", os.path.expanduser("~/kb_data/swe/scratch"))
OWNER = os.environ.get("OWNER", "swe-world")
SECRET = "world-secret-not-for-production"
APP = "http://127.0.0.1:58080"
CLIENT_CORES = {2, 3}
STACK_FILES = {"core": ["base.yaml"], "cache": ["base.yaml", "cache.yaml"], "faults": ["base.yaml", "faults.yaml"],
               "observe": ["base.yaml", "observe.yaml"], "replica": ["base.yaml", "replica.yaml"],
               "kafka": ["kafka.yaml"], "etcd": ["etcd.yaml"]}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def pin_client():
    os.sched_setaffinity(0, CLIENT_CORES)


# ------------------------------------------------------------------ docker
def sh(cmd, check=True, timeout=600):
    """Run a shell command; docker commands go through sg docker (this login predates the docker group)."""
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode:
        raise RuntimeError(f"failed ({r.returncode}): {cmd}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r.stdout


def docker(args, check=True, timeout=600):
    return sh("sg docker -c " + shlex.quote("docker " + args), check, timeout)


def compose_cmd(stack):
    files = " ".join(f"-f {os.path.join(STACKS, f)}" for f in STACK_FILES[stack])
    return f"compose -p swe-world-{stack} {files}"


def lock(cmd, wait=900):
    out = sh(f"sh {LOCK} {cmd} docker {OWNER} {wait if cmd == 'acquire' else ''}", check=False, timeout=wait + 30)
    if cmd == "acquire" and "acquired" not in out:
        raise RuntimeError("could not take the docker lock: " + out)
    return out


def hash_tree(paths, exts=(".py", ".sql", ".yaml", ".yml", ".json", ".txt", ".sh", ".js", "Dockerfile")):
    """A git-free content hash of files under the given paths (sorted relative paths and bytes)."""
    h = hashlib.sha256()
    for base in paths:
        base = os.path.join(WORLD, base)
        items = []
        for root, dirs, files in os.walk(base):
            dirs[:] = sorted(d for d in dirs if d not in ("__pycache__", ".pytest_cache"))
            for f in files:
                if f.endswith(exts) or f in exts:
                    items.append(os.path.join(root, f))
        for p in sorted(items):
            h.update(os.path.relpath(p, WORLD).encode())
            h.update(open(p, "rb").read())
    return h.hexdigest()[:16]


def app_hash():
    return hash_tree(["app", "model_stub"])


def stacks_hash():
    return hash_tree(["stacks"])


class Lab:
    """with Lab('core', env={...}) as lab: ...  lab.env holds what ran. The stack always comes down."""

    def __init__(self, stack, env=None, services=None, hold_lock=True):
        self.stack, self.extra_env, self.services, self.hold_lock = stack, env or {}, services, hold_lock
        self.env = {}

    def compose(self, args, check=True, timeout=600):
        envs = " ".join(f"{k}={shlex.quote(str(v))}" for k, v in self.extra_env.items())
        return sh("sg docker -c " + shlex.quote(f"{envs} docker {compose_cmd(self.stack)} {args}"), check, timeout)

    def __enter__(self):
        if self.hold_lock:
            lock("acquire")
        try:
            self.compose("down -v --remove-orphans", check=False)
            t = time.perf_counter()
            self.compose("up -d --wait --wait-timeout 240" + (" " + " ".join(self.services) if self.services else ""))
            self.env = {"stack": self.stack, "up_s": round(time.perf_counter() - t, 1), "containers": self.describe(),
                        "stack_env": self.extra_env}
            log(f"stack {self.stack} up in {self.env['up_s']} s")
        except BaseException:
            self.__exit__(None, None, None)
            raise
        return self

    def describe(self):
        """Every running container of the stack: image, digest, CPU and memory caps, pinning."""
        ids = self.compose("ps -q").split()
        out = {}
        for cid in ids:
            d = json.loads(docker(f"inspect {cid}"))[0]
            img = json.loads(docker(f"image inspect {d['Image']}"))[0]
            hc = d["HostConfig"]
            out[d["Config"]["Labels"].get("com.docker.compose.service", d["Name"])] = {
                "image": d["Config"]["Image"], "digest": (img.get("RepoDigests") or ["local build " + img["Id"][:19]])[0],
                "cpus": hc.get("NanoCpus", 0) / 1e9 or None, "cpuset": hc.get("CpusetCpus") or None,
                "mem_mib": hc.get("Memory", 0) // 2 ** 20 or None}
        return out

    def container(self, service):
        return self.compose(f"ps -q {service}").strip()

    def __exit__(self, *exc):
        try:
            self.compose("down -v --remove-orphans", check=False)
        finally:
            if self.hold_lock:
                lock("release")
        return False


def wait_until(fn, timeout_s, every_s=0.05, what="condition"):
    """A bounded wait: call fn() until it returns a truthy value or timeout_s passes (then raise)."""
    t = time.perf_counter()
    while time.perf_counter() - t < timeout_s:
        try:
            v = fn()
            if v:
                return v
        except Exception:
            pass
        time.sleep(every_s)
    raise TimeoutError(f"{what} not reached within {timeout_s} s")


# ------------------------------------------------------------------ environment
def machine():
    cpu = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
    mem = int(next(l.split()[1] for l in open("/proc/meminfo") if l.startswith("MemTotal"))) // 1024
    return {"cpu": cpu, "logical_cpus": os.cpu_count(), "mem_mib": mem, "kernel": platform.release(),
            "docker": docker("version --format '{{.Server.Version}}'", check=False).strip(),
            "compose": docker("compose version --short", check=False).strip(), "python": platform.python_version(),
            "client_cores": sorted(CLIENT_CORES), "load_1min": os.getloadavg()[0]}


def write_run(name, data):
    os.makedirs(RUNS, exist_ok=True)
    data = {"name": name, "date": time.strftime("%Y-%m-%d %H:%M:%S"), "app_hash": app_hash(),
            "stacks_hash": stacks_hash(), "machine": machine(), **data}
    path = os.path.join(RUNS, name + ".json")
    s = json.dumps(data, indent=1, sort_keys=False)
    assert len(s) < 900_000, f"{name}: run file too big ({len(s)} bytes); keep raw samples in {BIG}"
    open(path, "w").write(s + "\n")
    log("wrote", path, len(s), "bytes")
    return path


# ------------------------------------------------------------------ the app's world
sys.path.insert(0, os.path.join(WORLD, "app", "v3"))
from chatapp.auth import make_token  # noqa: E402  (the app's own token function)


def token(uid):
    return make_token(SECRET, uid)


TOKENS = {}


def auth(uid):
    if uid not in TOKENS:
        TOKENS[uid] = {"Authorization": "Bearer " + token(uid)}
    return TOKENS[uid]


def random_read(rng, query=""):
    """A random seeded conversation (1 to 100,000) and its owner: conversation c belongs to user (c - 1) // 10 + 1."""
    c = rng.randint(1, 100_000)
    return f"/v1/conversations/{c}/messages" + (("?" + query) if query else ""), auth((c - 1) // 10 + 1)


def parse_timing(h):
    return {k: float(v) for k, v in re.findall(r"(\w+);dur=([\d.]+)", h or "")}


# ------------------------------------------------------------------ statistics
def summarize(xs):
    if not len(xs):
        return {"n": 0}
    a = np.asarray(xs, dtype=float)
    q = lambda p: round(float(np.percentile(a, p)), 3)
    return {"n": int(a.size), "mean": round(float(a.mean()), 3), "p50": q(50), "p90": q(90), "p99": q(99),
            "p999": q(99.9), "max": round(float(a.max()), 3)}


def med_spread(vals):
    """Median of the repeats and their spread, (max - min) / median."""
    v = [x for x in vals if x is not None]
    if not v:
        return {"median": None, "spread": None, "repeats": vals}
    m = float(np.median(v))
    return {"median": round(m, 4), "spread": round((max(v) - min(v)) / m, 4) if m else None, "repeats": vals}


# ------------------------------------------------------------------ Prometheus text
def counters(url=APP + "/metrics"):
    out = {}
    for line in httpx.get(url, timeout=10).text.splitlines():
        if line and not line.startswith("#"):
            k, _, v = line.rpartition(" ")
            try:
                out[k] = float(v)
            except ValueError:
                pass
    return out


def delta(a, b, prefix):
    return {k: round(b[k] - a.get(k, 0.0), 3) for k in b if k.startswith(prefix) and b[k] - a.get(k, 0.0)}


def total(d, prefix, must=""):
    return sum(v for k, v in d.items() if k.startswith(prefix) and must in k)


# ------------------------------------------------------------------ load
def run_sequential(n, warmup=200, query="", seed=1, base=APP):
    """n requests one after another on one keep-alive connection: client total against the server's own split."""
    rng = random.Random(seed)
    rows = []
    with httpx.Client(base_url=base, timeout=30) as c:
        for k in range(n + warmup):
            path, h = random_read(rng, query)
            t0 = time.perf_counter()
            r = c.get(path, headers=h)
            tot = (time.perf_counter() - t0) * 1000
            if k >= warmup and r.status_code == 200:
                st = parse_timing(r.headers.get("server-timing"))
                server = sum(st.values())
                rows.append({"total": tot, "app": st.get("app", 0.0), "db": st.get("db", 0.0),
                             "cache": st.get("cache", 0.0), "net_and_framework": tot - server})
    return {k: summarize([r[k] for r in rows]) for k in ("total", "app", "db", "cache", "net_and_framework")}


# The generator's HTTP client is aiohttp: httpx's connection pool slows down badly with many requests in flight on many
# idle keep-alive connections (measured here 2026-12-20: 60 concurrent 100 ms requests took 244 ms with httpx after a
# warm-up, 103 ms with aiohttp; 300 took 4.7 s against 0.12 s), which would add client time to exactly the queued requests.
def _session(timeout):
    import aiohttp
    return aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0, force_close=False),
                                 timeout=aiohttp.ClientTimeout(total=timeout))


async def _open(rate, duration, arrivals, seed, query, warmup, base, timeout, keep):
    rng, arr = random.Random(seed), random.Random(seed + 1)
    res, lags = [], []
    async with _session(timeout) as c:
        async def one(t_sched, path, h, record):
            t_send = time.perf_counter()
            if record:
                lags.append((t_send - t_sched) * 1000)
            try:
                async with c.get(base + path, headers=h) as r:
                    await r.read()
                    st = parse_timing(r.headers.get("server-timing"))
                    out = (r.status, (time.perf_counter() - t_sched) * 1000, st, r.headers.get("x-cache"))
            except Exception as e:
                out = (type(e).__name__, (time.perf_counter() - t_sched) * 1000, {}, None)
            if record:
                res.append(out)

        tasks = []
        t0 = time.perf_counter() + 0.05
        t, end_warm, end = t0, t0 + warmup, t0 + warmup + duration
        while True:
            t += arr.expovariate(rate) if arrivals == "poisson" else 1.0 / rate
            if t > end:
                break
            d = t - time.perf_counter()
            if d > 0:
                await asyncio.sleep(d)
            path, h = random_read(rng, query)
            tasks.append(asyncio.create_task(one(t, path, h, t >= end_warm)))
        await asyncio.gather(*tasks)
    ok = [r[1] for r in res if r[0] == 200]
    codes = {}
    for r in res:
        codes[str(r[0])] = codes.get(str(r[0]), 0) + 1
    out = {"arrivals": arrivals, "rate": rate, "duration_s": duration, "warmup_s": warmup, "sent": len(res),
           "ok": len(ok), "success": round(len(ok) / max(1, len(res)), 4), "codes": codes,
           "latency_ms": summarize(ok), "latency_all_ms": summarize([r[1] for r in res]),
           "server_ms": summarize([sum(r[2].values()) for r in res if r[0] == 200]),
           "db_ms": summarize([r[2].get("db", 0) for r in res if r[0] == 200]),
           "send_lag_ms": summarize(lags), "client": "aiohttp"}
    if keep:
        out["samples_ms"] = [round(x, 3) for x in ok]
    return out


def run_open(rate, duration, arrivals="poisson", seed=1, query="", warmup=3.0, base=APP, timeout=60.0, keep=False):
    """Open-loop load (see module doc). arrivals: 'poisson' (exponential gaps) or 'even' (equal gaps)."""
    return asyncio.run(_open(rate, duration, arrivals, seed, query, warmup, base, timeout, keep))


async def _closed(users, duration, seed, query, base, warmup):
    rng = random.Random(seed)
    lat, stop = [], [False]
    async with _session(60) as c:
        async def user():
            while not stop[0]:
                path, h = random_read(rng, query)
                t = time.perf_counter()
                async with c.get(base + path, headers=h) as r:
                    await r.read()
                    if r.status == 200 and t >= t_rec:
                        lat.append((time.perf_counter() - t) * 1000)
        t_rec = time.perf_counter() + warmup
        tasks = [asyncio.create_task(user()) for _ in range(users)]
        await asyncio.sleep(warmup + duration)
        stop[0] = True
        await asyncio.gather(*tasks)
    return {"users": users, "duration_s": duration, "requests": len(lat), "rps": round(len(lat) / duration, 2),
            "latency_ms": summarize(lat)}


def run_closed(users, duration, seed=1, query="", base=APP, warmup=2.0):
    return asyncio.run(_closed(users, duration, seed, query, base, warmup))


async def burst(n, path, headers, base=APP):
    """n requests released at the same instant on n connections opened beforehand (raw HTTP/1.1, one request per
    connection), so they really arrive together. Returns [(status, ms, x-cache)] and the wall time in ms."""
    host, port = base.split("//")[1].split(":")
    conns = [await asyncio.open_connection(host, int(port)) for _ in range(n)]
    hdr = "".join(f"{k}: {v}\r\n" for k, v in headers.items())
    req = f"GET {path} HTTP/1.1\r\nHost: {host}\r\n{hdr}Connection: close\r\n\r\n".encode()

    async def one(rw):
        rd, wr = rw
        t = time.perf_counter()
        wr.write(req)
        await wr.drain()
        data = await rd.read()
        ms = (time.perf_counter() - t) * 1000
        wr.close()
        head = data.split(b"\r\n\r\n", 1)[0].decode(errors="replace").split("\r\n")
        status = int(head[0].split()[1])
        hs = {l.split(":", 1)[0].lower(): l.split(":", 1)[1].strip() for l in head[1:] if ":" in l}
        return status, ms, hs.get("x-cache")
    t = time.perf_counter()
    res = await asyncio.gather(*[one(rw) for rw in conns])
    return res, (time.perf_counter() - t) * 1000


def k6(lab, script, env, summary_name):
    """Run a k6 script (harness/k6/) on the stack's network; returns k6's summary export as a dict."""
    out_host = os.path.join(os.environ["KB_SCRATCH"], "k6")
    os.makedirs(out_host, exist_ok=True)
    os.chmod(out_host, 0o777)
    envs = " ".join(f"-e {k}={v}" for k, v in env.items())
    lab.compose(f"run --rm -v {out_host}:/out k6 run -q --summary-export /out/{summary_name}.json "
                f"--summary-trend-stats 'avg,med,p(90),p(99),max' {envs} /scripts/{script}", timeout=900)
    return json.load(open(os.path.join(out_host, summary_name + ".json")))


if __name__ == "__main__":
    print(json.dumps({"app_hash": app_hash(), "stacks_hash": stacks_hash(), "machine": machine()}, indent=1))
