"""Lesson 3's measured runs: every number on the page about the app's tests comes from a file this script writes
(src/runs/l3_<part>.json), read by src/code/l3_page.py. Run from this folder with the lesson's venv
(a venv outside the repository: the world's pinned app libraries plus pytest 8.4.2, Hypothesis, testcontainers, mutmut, coverage):
    sg docker -c "sh -c 'KB_SCRATCH=<scratch folder> <venv>/bin/python l3_runs.py unit spend model integ e2e flaky'"
Containers run one lab at a time under the docker lock (owner swe-l3), each stopped when its run ends; three repeats of each
part; counts are exact for the run, timings rough (one shared machine; the inference course uses the GPUs meanwhile)."""
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "runs"
WORLD = HERE.parents[2] / "src" / "world"
REPO = HERE.parents[5]
LOCK = REPO / ".claude/skills/explainer-page/scripts/lock.sh"
PY = sys.executable
OWNER = "swe-l3"
ENV = dict(os.environ, TESTCONTAINERS_RYUK_DISABLED="true", KB_SCRATCH=os.environ["KB_SCRATCH"])
REPEATS = 3


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def versions():
    out = sh([PY, "-c", "import pytest,hypothesis,testcontainers,fastapi,asyncpg,httpx;import importlib.metadata as m;"
              "print({k: m.version(k) for k in ['pytest','hypothesis','testcontainers','fastapi','asyncpg','httpx','mutmut','coverage','pytest-repeat']})"])
    return eval(out.stdout.strip())


def machine():
    return {"cpu": "AMD Ryzen 9 9950X (16 cores)", "kernel": platform.release(), "python": platform.python_version(),
            "docker": sh(["docker", "version", "--format", "{{.Server.Version}}"]).stdout.strip()}


def pytest_run(args, env=None, cwd=HERE):
    """Run pytest once; return outcome per test (passed/failed/skipped), seconds per test, the summary line, wall time
    and the first line of each failure's message."""
    with tempfile.TemporaryDirectory() as d:
        xml = Path(d) / "j.xml"
        t0 = time.perf_counter()
        r = sh([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:randomly", f"--junitxml={xml}", *args],
               env=env or ENV, cwd=cwd)
        wall = time.perf_counter() - t0
        tests = {}
        if xml.exists():
            for tc in ET.parse(xml).getroot().iter("testcase"):
                name = tc.get("name")
                f = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
                tests[name] = {"outcome": "failed" if f is not None else (("xfailed" if (tc.find("skipped").get("type") == "pytest.xfail") else "skipped")
                                                                       if tc.find("skipped") is not None else "passed"),
                               "seconds": float(tc.get("time", 0)),
                               "message": (f.get("message") or "").splitlines()[0][:300] if f is not None else "",
                               "props": {q.get("name"): q.get("value") for q in tc.iter("property")}}   # record_property() values
    summary = [l for l in r.stdout.strip().splitlines() if re.search(r"\d+ (passed|failed)", l)]
    return {"tests": tests, "summary": summary[-1] if summary else r.stdout[-300:], "wall_s": round(wall, 3)}


def locked(fn):
    if sh(["sh", str(LOCK), "acquire", "docker", OWNER, "600"], env=ENV).returncode != 0:
        sys.exit("docker lock not acquired")
    try:
        return fn()
    finally:
        sh(["sh", str(LOCK), "release", "docker", OWNER], env=ENV)


def write(name, data):
    data.update(date=time.strftime("%Y-%m-%d"), machine=machine(), versions=versions())
    text = json.dumps(data, indent=1, ensure_ascii=True).replace(str(Path.home()), "~")   # no home paths in the repo
    (RUNS / f"l3_{name}.json").write_text(text + "\n")
    print("wrote", name)


def part_unit():
    """The app's own unit tests (the world's app/v3/tests/test_units.py): no database, no network."""
    reps = [pytest_run([str(WORLD / "app/v3/tests/test_units.py"), "--rootdir", str(WORLD)], cwd=WORLD) for _ in range(REPEATS)]
    write("unit", {"setup": "The world's 14 unit tests of the app (tokens, the breaker, the retry budget, the timeout per attempt), "
                            "pytest on the host, no containers; three repeats.", "repeats": reps})


def part_spend():
    """The concurrency test against a fake store and a real Postgres (testcontainers), both ways of spending."""
    def run():
        reps = []
        for _ in range(REPEATS):
            with tempfile.NamedTemporaryFile(suffix=".json") as t:
                rep = pytest_run(["test_spend.py"], env=dict(ENV, L3_TIMES_OUT=t.name))
                rep["times"] = json.loads(Path(t.name).read_text() or "{}")
            reps.append(rep)
        return reps
    write("spend", {"setup": "test_spend.py: 50 spends of one credit released together (asyncio.gather) against a balance of 10; "
                             "a fake store (a dict in memory), the same fake pausing between read and write, and Postgres 17.6 in a throwaway container started by testcontainers "
                             "(cores 8 and 9, 1 GiB), reached through a pool of 10 connections like the app's; three repeats.",
                    "repeats": locked(run)})


def part_model():
    def run():
        reps = []
        for _ in range(REPEATS):
            with tempfile.NamedTemporaryFile(suffix=".json") as t:
                rep = pytest_run(["test_model_call.py"], env=dict(ENV, L3_TIMES_OUT=t.name))
                rep["times"] = json.loads(Path(t.name).read_text() or "{}")
            reps.append(rep)
        return reps
    write("model", {"setup": "test_model_call.py: the app in the test process (FastAPI's TestClient), the model stub in the same "
                             "process behind the app's HTTP client (httpx's ASGI transport), set to fail, hang or cut on command, "
                             "its delays set to 0; Postgres 17.6 from testcontainers with the app's schema; three repeats.",
                    "repeats": locked(run)})


def part_integ():
    """The world's 10 integration tests (app/v3/tests/test_app.py) against a fresh, seeded Postgres from testcontainers;
    and the line coverage of the app's code by its 24 tests (unit and integration together), once."""
    code = r'''
import asyncio, json, os, subprocess, sys, time
sys.path.insert(0, %r)
from testcontainers.community.postgres import PostgresContainer
import asyncpg
W = %r
t0 = time.perf_counter()
pg = (PostgresContainer(%r, username="app", password="app", dbname="app", driver=None)
      .with_name("swe-l3-integ").with_kwargs(mem_limit="1g", nano_cpus=2_000_000_000, cpuset_cpus="8,9"))
with pg:
    dsn = pg.get_connection_url(); start = time.perf_counter() - t0
    async def load():
        c = await asyncpg.connect(dsn)
        await c.execute(open(W + "/app/schema.sql").read()); t = time.perf_counter()
        await c.execute(open(W + "/app/seed.sql").read()); await c.close(); return time.perf_counter() - t
    t1 = time.perf_counter(); seed = asyncio.run(load()); schema_seed = time.perf_counter() - t1
    env = dict(os.environ, TEST_DSN=dsn)
    cmd = sys.argv[1:]
    t2 = time.perf_counter(); r = subprocess.run(cmd, env=env, cwd=W, capture_output=True, text=True); tests = time.perf_counter() - t2
    print(json.dumps({"container_start_s": start, "schema_and_seed_s": schema_seed, "seed_s": seed, "tests_wall_s": tests,
                      "out": r.stdout[-2500:]}))
'''
    from conftest import PG_IMAGE
    prog = code % (str(HERE), str(WORLD), PG_IMAGE)

    def run():
        reps = []
        for _ in range(REPEATS):
            with tempfile.TemporaryDirectory() as d:
                xml = Path(d) / "j.xml"
                r = sh([PY, "-c", prog, PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:randomly",
                        f"--junitxml={xml}", "app/v3/tests/test_app.py"], env=ENV)
                rep = json.loads(r.stdout.strip().splitlines()[-1])
                rep["tests"] = {tc.get("name"): {"outcome": "failed" if tc.find("failure") is not None else "passed",
                                                 "seconds": float(tc.get("time"))} for tc in ET.parse(xml).getroot().iter("testcase")}
                reps.append(rep)
        with tempfile.TemporaryDirectory() as d:     # coverage of chatapp by the unit and the integration tests together
            r = sh([PY, "-c", prog, PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:randomly",
                    "--cov=chatapp", "--cov-branch", f"--cov-report=json:{d}/cov.json", "--cov-report=term",
                    "app/v3/tests/test_units.py", "app/v3/tests/test_app.py"], env=dict(ENV, COVERAGE_FILE=f"{d}/.coverage"))   # keep coverage's data file out of the world
            cov = json.loads(Path(d, "cov.json").read_text())
            covd = {"totals": cov["totals"], "files": {Path(f).name: v["summary"] for f, v in cov["files"].items()},
                    "missing_lines": {Path(f).name: v["missing_lines"] for f, v in cov["files"].items()}}
        return reps, covd
    reps, covd = locked(run)
    write("integ", {"setup": "The world's 10 integration tests (app/v3/tests/test_app.py: the app in the test process, the model "
                             "stub in the same process, Postgres real) against Postgres 17.6 in a throwaway container from "
                             "testcontainers, loaded with the app's schema and the seeded world (10,000 users, 100,000 "
                             "conversations, 600,000 messages); three repeats. Coverage: the 14 unit and 10 integration tests "
                             "together, line and branch coverage of the app's package chatapp (coverage.py through pytest-cov), once.",
                    "repeats": reps, "coverage": covd})


def part_e2e():
    """The stack is started with the same command stack.sh runs (compose up --wait), under this script's own docker lock,
    so the time measured is the stack's start, not a wait for the lock."""
    stacks = WORLD / "stacks"
    dc = ["docker", "compose", "-p", "swe-world-core", "-f", "base.yaml"]

    def run():
        reps = []
        for _ in range(REPEATS):
            t0 = time.perf_counter()
            up = sh([*dc, "up", "-d", "--wait", "--wait-timeout", "180"], cwd=stacks)
            up_s = time.perf_counter() - t0
            try:
                if up.returncode != 0:
                    sys.exit("stack up failed: " + up.stderr[-500:])
                image = sh(["docker", "inspect", "--format", "{{.Image}}", "swe-world-core-app-1"]).stdout.strip()
                rep = pytest_run(["test_e2e.py"])
            finally:
                t1 = time.perf_counter()
                sh([*dc, "down", "-v", "--remove-orphans"], cwd=stacks)
                down_s = time.perf_counter() - t1
            rep.update(stack_up_s=round(up_s, 3), stack_down_s=round(down_s, 3), app_image=image)
            reps.append(rep)
        return reps
    write("e2e", {"setup": "test_e2e.py over HTTP against the world's core stack (the app v3 in its container on core 14, "
                           "Postgres 17.6 seeded on cores 8 and 9, the model stub on core 10 at its default timings, 35.1 ms "
                           "to the first token and 9.73 ms a token), started fresh with the command stack.sh up core runs "
                           "(docker compose up --wait: until every container passes its health check) and stopped with "
                           "down -v, for each of three repeats.",
                  "repeats": locked(run)})


def part_flaky():
    """The old page's two flaky tests (src/experiments/flaky), rerun on this machine."""
    fl = HERE.parent / "experiments/flaky"
    batches = []
    for _ in range(6):
        r = sh([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:randomly", "--count=2000",
                "test_flaky_random.py"], cwd=fl, env=ENV)
        batches.append([l for l in r.stdout.splitlines() if re.search(r"\d+ (passed|failed)", l)][-1])
    fixed = sh([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:randomly", "--count=2000",
                "test_fixed_random.py"], cwd=fl, env=ENV).stdout.strip().splitlines()[-1]
    orders = {}
    for f in ("test_flaky_order.py", "test_fixed_order.py"):
        bad = 0
        for s in range(200):
            r = sh([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "randomly", f"-p", "no:repeat",
                    f"--randomly-seed={s + 1}", f], cwd=fl, env=ENV)
            bad += r.returncode != 0
        orders[f] = {"orders": 200, "failed": bad}
    write("flaky", {"setup": "The old page's flaky tests rerun on this machine: test_flaky_random.py 6 batches of 2,000 runs "
                             "(pytest-repeat, --count=2000, pytest-randomly off so the global random generator is not reseeded), "
                             "the fixed test 2,000 runs; the order-dependent pair under 200 random orders (pytest-randomly, "
                             "seeds 1 to 200).",
                    "random_batches": batches, "fixed_random": fixed, "orders": orders})


if __name__ == "__main__":
    RUNS.mkdir(exist_ok=True)
    for p in sys.argv[1:]:
        globals()["part_" + p]()
