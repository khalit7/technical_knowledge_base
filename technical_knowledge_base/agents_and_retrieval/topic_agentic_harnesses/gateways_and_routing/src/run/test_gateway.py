"""Does the small gateway answer finch in every case? It starts gateway.py and two stand-in providers as programs of their own, and asks. usage: python3 -B test_gateway.py    writes test_gateway.json; exit 1 on a failure."""
import json, os, pathlib, socket, subprocess, sys, tempfile, time, urllib.error, urllib.request
HERE = pathlib.Path(__file__).resolve().parent; REPLY = "Hello, this is the whole reply."
def post(port, path, body):
    q = urllib.request.Request(f"http://127.0.0.1:{port}{path}", json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=30) as a: return a.status, a.read().decode()
    except urllib.error.HTTPError as e: return e.code, e.read().decode()
    except Exception as e: return type(e).__name__, ""
def up(port):
    for _ in range(100):
        try: socket.create_connection(("127.0.0.1", port), 1).close(); return
        except OSError: time.sleep(.05)
    raise SystemExit(f"nothing listens on {port}")
CASES = [  # name, plan of A, plan of B, extra fields of the question, (status, who was asked with which result)
    ("an answer at once", ["ok"], [], {}, (200, [["small", 200]])),
    ("503 once", ["503", "ok"], [], {}, (200, [["small", 503], ["small", 200]])),
    ("cut off in the middle, once", ["cut", "ok"], [], {}, (200, [["small", 504], ["small", 200]])),
    ("cut off each time: B answers", ["cut"] * 3, ["ok"], {}, (200, [["small", 504]] * 3 + [["other", 200]])),
    ("both cut off each time", ["cut"] * 3, ["cut"] * 3, {}, (504, [["small", 504]] * 3 + [["other", 504]] * 3)),
    ("both say 503", ["503"] * 3, ["503"] * 3, {}, (503, [["small", 503]] * 3 + [["other", 503]] * 3)),
    ("an unknown model name", [], [], {"model": "smal"}, (404, [])),
    ("a stream", ["ok"], [], {"stream": True}, (200, [["small", 200]])),
    ("a stream cut off (without a length, it looks whole: a known gap)", ["cut"], [], {"stream": True}, (200, [["small", 200]])),
    ("afterwards the gateway still answers", ["ok"], [], {}, (200, [["small", 200]]))]
box = pathlib.Path(tempfile.mkdtemp(prefix="l18_")); rec = box / "record.jsonl"; rec.write_text(json.dumps({"kind": "model", "text": REPLY, "tokens_in": 40, "tokens_out": 8}) + "\n"); log = box / "gateway.jsonl"; log.touch(); P, out, bad = [], {}, 0
try:
    for n, p in (("A", 8601), ("B", 8602)): P.append(subprocess.Popen([sys.executable, "-B", str(HERE / "stand.py"), n, str(p), str(box / "servers.jsonl")]))
    err = open(box / "stderr", "w"); P.append(subprocess.Popen([sys.executable, "-B", str(HERE / "gateway.py"), str(log)], env={**os.environ, "KEY_A": "a", "KEY_B": "b"}, stderr=err))
    for p in (8600, 8601, 8602): up(p)
    for name, a, b, more, want in CASES:
        for port, plan in ((8601, a), (8602, b)): post(port, "/__set", {"record": str(rec), "plan": {"1": list(plan)}})
        k = len(log.read_text().splitlines()); status, text = post(8600, "/v1/chat/completions", {"model": "small", "messages": [{"role": "user", "content": "hello"}], **more}); time.sleep(.1)
        lines = [json.loads(x) for x in log.read_text().splitlines()[k:]]; got = (status, lines[0]["tried"] if len(lines) == 1 else lines); right = got == want and (status != 200 or (("[DONE]" in text) == (a != ["cut"]) if more.get("stream") else "whole reply" in text))
        bad += not right; out[name] = {"status": status, "tried": got[1], "right": right}; print("ok  " if right else "WRONG", name, got if not right else status)
    crash = (box / "stderr").read_text(); bad += bool(crash); print(crash[-600:])
finally:
    for p in P: p.terminate(); p.wait()
(HERE / "test_gateway.json").write_text(json.dumps(out, indent=1) + "\n"); print("wrong", bad); sys.exit(bool(bad))
