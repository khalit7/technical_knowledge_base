"""finch works on closing-time; stand-in servers play the recorded replies (closing-time, try 1) and fail when told to. The program, the tools (in the world's sandbox) and the gateway are real.
usage: python3 -B live.py    writes live.json. No model, no graphics card, no network beyond this computer."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, time, urllib.request
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "src/world")); import finch, sandbox
KB = pathlib.Path.home() / "kb_data/agents"; RECORD = KB / "world/records/loop_small/closing-time_1.jsonl"; START = KB / "world/tasks/closing-time/start"
TASK = json.loads(open(RECORD).readline())["messages"][1]["content"]
def tell(port, **k): urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/__set", json.dumps({"record": str(RECORD), **k}).encode())).read()
def one(name, direct, plan, always=None):
    box = pathlib.Path(tempfile.mkdtemp(prefix="l18_")); log, glog = box / "servers.jsonl", box / "gateway.jsonl"; glog.touch(); log.touch(); P = []
    try:
        for n, p in (("A", 8601), ("B", 8602)): P.append(subprocess.Popen([sys.executable, "-B", str(HERE / "stand.py"), n, str(p), str(log)]))
        P.append(subprocess.Popen([sys.executable, "-B", str(HERE / "gateway.py"), str(glog)], env={**os.environ, "KEY_A": "key-of-A", "KEY_B": "key-of-B"})); time.sleep(1.2)
        tell(8601, plan=plan, tag=name); tell(8602, tag=name)
        project = sandbox.copy_project(START, box); events = []; t = time.time()
        end = finch.work(TASK, project, finch.Settings(model="small", server="http://127.0.0.1:" + ("8601" if direct else "8600") + "/v1"), events.append); sec = round(time.time() - t, 1); time.sleep(.3)
        repaired = "when.time() < closes" in (project / "kiosk/hours.py").read_text()
        r = {"end": [e for e in events if e["kind"] == "end"][-1], "seconds": sec, "replies": sum(e["kind"] == "model" for e in events), "actions": [[e["name"], str(list(e["args"].values())[0])[:60], e["result"][:80]] for e in events if e["kind"] == "tool"], "file repaired": repaired,
             "servers": [{k: x[k] for k in ("server", "reply", "status", "tokens_in", "cached", "tokens_out", "key")} for x in map(json.loads, open(log))], "gateway": [json.loads(x) for x in open(glog)]}
    finally:
        for p in P: p.terminate(); p.wait()
        shutil.rmtree(box)
    print("##", name, r["seconds"], r["end"]["why"], repr(r["end"]["reply"][:80]), r["replies"], len(r["actions"]), repaired); [print("  ", x) for x in r["servers"]]; return r
out = {"no failure": one("no failure", False, {}), "no gateway, 503 at reply 4": one("direct", True, {"4": ["503"]}), "gateway, 503 once at reply 4": one("once", False, {"4": ["503"]}),
       "gateway, A down from reply 4 on": one("down", False, {"4": ["503"] * 9, "5": ["503"] * 9})}
(HERE / "live.json").write_text(json.dumps(out, indent=1) + "\n")
