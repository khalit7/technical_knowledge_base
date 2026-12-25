"""Does check_runs.state score like the world's runner? The world's kept differences (records/loop_small) put on a fresh copy and scored by both. No model."""
import json, pathlib, shutil, subprocess, sys, tempfile
import check_runs as C
from concurrent.futures import ThreadPoolExecutor
def one(p):
    e = [json.loads(x) for x in p.read_text().splitlines()]; s = [x for x in e if x["kind"] == "score"][-1]; t = p.stem.rsplit("_", 1)[0]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); q = C.S.copy_project(C.BIG / "tasks" / t / "start", tmp)
    try:
        for f, d in s["changed"].items(): subprocess.run(["patch", "-s", "-p1", "--no-backup-if-mismatch"], cwd=q, input=d.encode(), capture_output=True)
        if C.runner.changes(C.BIG / "tasks" / t / "start", q) != s["changed"]: return "not rebuilt"
        return "same" if C.state(t, q)["passed"] == s["passed"] else "differs " + p.stem
    finally: shutil.rmtree(tmp, ignore_errors=True)
import collections
with ThreadPoolExecutor(4) as ex: print(collections.Counter(ex.map(one, sorted((C.BIG / "records/loop_small").glob("*_*.jsonl")))))
