"""Lesson 4's measured runs: the refactor's steps, the one-jump rewrite and the two bug fixes, each tested and measured.
Every number on the page about them comes from the file this writes, src/runs/l4_steps.json.

For each step (steps/step<N>.py, made by make_steps.py) and each fix (fixes/, made by make_fixes.py):
  - the characterization tests (tests_v1 until the decision at step 8, tests_v2 after it, tests_v3 for the fixes),
    three repeats each; outcomes per test (they are the same in every repeat, which the script checks), pytest's time;
  - radon's cyclomatic complexity of send_message and of every function the step adds, physical lines of each;
  - ruff's findings on the file (rules C901 complexity, PLR0911/PLR0912/PLR0915 returns, branches, statements, BLE blind except);
  - the diff from the step before: lines added and removed, and hunks (separate places changed).
Run from this folder, holding the docker lock (one Postgres container per pytest session, stopped at its end):
    sg docker -c "sh -c 'KB_SCRATCH=<scratch> <venv>/bin/python run_steps.py'"
venv: the world's pinned app libraries plus pytest 8.4.2, testcontainers 4.15.0, radon, ruff (src/README.md)."""
import ast
import difflib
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
from statistics import median

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "runs"
REPO = HERE.parents[5]
LOCK = REPO / ".claude/skills/explainer-page/scripts/lock.sh"
PY = sys.executable
BIN = Path(PY).parent
OWNER = "swe-l4"
REPEATS = 3
ENV = dict(os.environ, TESTCONTAINERS_RYUK_DISABLED="true")
sys.path.insert(0, str(HERE))
from step_edits import NAMES  # noqa: E402
from concerns_step0 import LABELS, NAMES as CONCERNS  # noqa: E402


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def pytest_once(module, tests, extra=(), env=None):
    with tempfile.TemporaryDirectory() as d:
        xml = Path(d) / "j.xml"
        e = dict(ENV, STEP_MODULE=module, **(env or {}))
        t0 = time.perf_counter()
        r = sh([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}", tests, *extra], env=e, cwd=HERE)
        wall = time.perf_counter() - t0
        out, secs = {}, 0.0
        root = ET.parse(xml).getroot() if xml.exists() else None
        if root is not None:
            for ts in root.iter("testsuite"):
                secs = float(ts.get("time", 0))
            for tc in root.iter("testcase"):
                f = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
                out[tc.get("name")] = {"outcome": "failed" if f is not None else ("skipped" if tc.find("skipped") is not None else "passed"),
                                       "message": (f.get("message") or "").splitlines()[0][:240] if f is not None else ""}
    summary = [l for l in r.stdout.strip().splitlines() if re.search(r"\d+ (passed|failed)", l)]
    return {"tests": out, "pytest_s": round(secs, 3), "wall_s": round(wall, 3), "summary": summary[-1] if summary else r.stdout[-300:]}


def pytest_rep(module, tests, extra=(), env=None):
    reps = [pytest_once(module, tests, extra, env) for _ in range(REPEATS)]
    first = {k: v["outcome"] for k, v in reps[0]["tests"].items()}
    same = all({k: v["outcome"] for k, v in r["tests"].items()} == first for r in reps)
    failed = sorted(k for k, v in first.items() if v != "passed")
    return {"module": module, "tests_dir": tests, "n": len(first), "passed": sum(v == "passed" for v in first.values()),
            "failed": failed, "messages": {k: reps[0]["tests"][k]["message"] for k in failed},
            "same_in_every_repeat": same, "pytest_s_median": round(median(r["pytest_s"] for r in reps), 3),
            "pytest_s_repeats": [r["pytest_s"] for r in reps], "summary": reps[0]["summary"]}


def functions(path, names=None):
    """{name: {cc, lines}} for every top-level function and method in the file (radon cc; physical lines from ast)."""
    src = path.read_text()
    cc = {}
    r = sh([str(BIN / "radon"), "cc", "-s", "-j", str(path)])
    for b in json.loads(r.stdout)[str(path)]:
        key = f"{b['classname']}.{b['name']}" if b.get("classname") else b["name"]
        cc[key] = b["complexity"]
    out = {}
    tree = ast.parse(src)
    for node in tree.body:
        items = [(node.name, node)] if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else []
        if isinstance(node, ast.ClassDef):
            items += [(f"{node.name}.{m.name}", m) for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for name, n in items:
            if names is None or name in names or name.split(".")[0] in names:
                out[name] = {"cc": cc.get(name), "lines": n.end_lineno - n.lineno + 1}
    return out


def ruff(path):
    r = sh([str(BIN / "ruff"), "check", "--no-cache", "--isolated", "--line-length", "130", "--select",
            "C901,PLR0911,PLR0912,PLR0915,BLE", "--output-format", "json", str(path)])
    return [{"code": f["code"], "message": f["message"], "line": f["location"]["row"]} for f in json.loads(r.stdout or "[]")]


def diffstat(a, b):
    a, b = a.read_text().splitlines(), b.read_text().splitlines()
    d = list(difflib.unified_diff(a, b, lineterm="", n=0))
    hunks = sum(1 for l in d if l.startswith("@@"))
    add = sum(1 for l in d if l.startswith("+") and not l.startswith("+++"))
    rem = sum(1 for l in d if l.startswith("-") and not l.startswith("---"))
    return {"added": add, "removed": rem, "hunks": hunks, "diff": "\n".join(difflib.unified_diff(a, b, lineterm="", n=2))}


HANDLER_PARTS = ["send_message", "model_policy", "release_key", "open_turn", "cancel_turn", "save_reply", "current_user",
                 "reply_events", "whole_reply", "sse", "prepend", "Turn", "Event", "MODEL_ERRORS"]


def region_lines(path):
    """Physical lines from the first helper the refactor adds (or the handler's decorator at step 0) to the end."""
    lines = path.read_text().splitlines()
    starts = [i for i, l in enumerate(lines) if l.startswith(("# What a failed model call", "async def release_key",
              "def model_policy", '@app.post("/v1/conversations/{cid}/messages")', "@dataclass", "# The one-jump"))]
    return len(lines) - min(starts)


def concern_runs():
    """At step 0: lines per concern and the separate runs of lines each concern is split into (neutral lines skipped)."""
    seq = [LABELS[i] for i in sorted(LABELS) if LABELS[i] != "-"]
    runs = {c: 0 for c in CONCERNS}
    prev = None
    for c in seq:
        if c != prev:
            runs[c] += 1
        prev = c
    return {"lines": {c: sum(1 for v in LABELS.values() if v == c) for c in CONCERNS}, "runs": runs,
            "labels": LABELS, "names": CONCERNS}


def versions():
    import importlib.metadata as m
    return {k: m.version(k) for k in ["pytest", "testcontainers", "fastapi", "starlette", "uvicorn", "httpx", "asyncpg",
                                      "pydantic", "radon", "ruff"]}


def locked(fn):
    if sh(["sh", str(LOCK), "acquire", "docker", OWNER, "600"], env=ENV).returncode != 0:
        sys.exit("docker lock not acquired")
    try:
        return fn()
    finally:
        sh(["sh", str(LOCK), "release", "docker", OWNER], env=ENV)


def main():
    steps, S = [], HERE / "steps"
    for k in range(0, 11):
        p = S / f"step{k}.py"
        rec = {"step": k, "name": NAMES.get(k, "The handler as it is"), "functions": functions(p, HANDLER_PARTS),
               "region_lines": region_lines(p), "ruff": [f for f in ruff(p) if f["line"] >= 200]}
        rec["handler"] = rec["functions"]["send_message"]
        if k:
            rec["diff"] = diffstat(S / f"step{k - 1}.py", p)
        tests = "tests_v1" if k <= 8 else "tests_v2"
        rec["tests"] = pytest_rep(f"steps.step{k}", tests)
        if k == 8:     # the decision: the pinned test updated in its own commit
            rec["tests_after_decision"] = pytest_rep("steps.step8", "tests_v2")
            rec["test_diff"] = diffstat(HERE / "tests_v1/test_send.py", HERE / "tests_v2/test_send.py")
        steps.append(rec)
        print("step", k, rec["tests"]["summary"], rec["handler"], flush=True)
    rw = HERE / "steps/rewrite.py"
    rewrite = {"functions": functions(rw, HANDLER_PARTS), "region_lines": region_lines(rw),
               "diff_from_step0": diffstat(S / "step0.py", rw), "diff_from_step10": diffstat(S / "step10.py", rw),
               "tests": pytest_rep("steps.rewrite", "tests_v2")}
    rewrite["handler"] = rewrite["functions"]["send_message"]
    print("rewrite", rewrite["tests"]["summary"], flush=True)
    untested = {m: pytest_rep(f"steps.{m}", "probes", env={"OUTBOX": "1"}) for m in ("step10", "rewrite")}
    F = HERE / "fixes"
    fixes = {"step10": {"before": pytest_rep("steps.step10", "tests_v3"), "A": pytest_rep("fixes.step10_fixA", "tests_v3"),
                        "AB": pytest_rep("fixes.step10_fixAB", "tests_v3"),
                        "diff_A": diffstat(S / "step10.py", F / "step10_fixA.py"),
                        "diff_B": diffstat(F / "step10_fixA.py", F / "step10_fixAB.py")},
             "step0": {"before": pytest_rep("steps.step0", "tests_v3", ["-k", "not test_04"]),
                       "A": pytest_rep("fixes.step0_fixA", "tests_v3", ["-k", "not test_04"]),
                       "AB": pytest_rep("fixes.step0_fixAB", "tests_v3", ["-k", "not test_04"]),
                       "diff_A": diffstat(S / "step0.py", F / "step0_fixA.py"),
                       "diff_B": diffstat(F / "step0_fixA.py", F / "step0_fixAB.py")},
             "tests_v3_diff": diffstat(HERE / "tests_v2/test_send.py", HERE / "tests_v3/test_send.py")}
    for k in ("step0", "step10"):
        fixes[k]["fixed_functions"] = functions(F / f"{k}_fixAB.py", HANDLER_PARTS)
    print("fixes", {k: (fixes[k]["diff_A"]["added"], fixes[k]["diff_A"]["hunks"]) for k in ("step0", "step10")}, flush=True)
    data = {"date": time.strftime("%Y-%m-%d"), "repeats": REPEATS, "steps": steps, "rewrite": rewrite, "untested_outbox": untested,
            "fixes": fixes, "concerns_step0": concern_runs(),
            "machine": {"cpu": "AMD Ryzen 9 9950X (16 cores)", "kernel": platform.release(), "python": platform.python_version(),
                        "docker": sh(["docker", "version", "--format", "{{.Server.Version}}"]).stdout.strip()},
            "versions": versions(),
            "setup": "Postgres 17.6 in a container (testcontainers; 2 CPUs on cores 8 and 9, 1 GiB; the world's schema, no seed), "
                     "the world's model stub and the app copy each served by uvicorn in a thread of the test process on "
                     "127.0.0.1 (first token 0 ms, 1 ms a token), the tests as HTTP clients (httpx)."}
    text = json.dumps(data, indent=1, ensure_ascii=True).replace(str(Path.home()), "~")
    (RUNS / "l4_steps.json").write_text(text + "\n")
    print("wrote runs/l4_steps.json")


if __name__ == "__main__":
    locked(main)
