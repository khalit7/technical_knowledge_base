"""A stand-in for the model: a small server on this computer that speaks the API's language and answers from a script. No model, no cost, no login.
SCRIPT: a list of replies; a reply is a list of blocks: "text", or ["tool name", {arguments}]. The n-th reply is given when the request holds n-1 earlier replies. Or a function that looks at the request and gives the reply."""
import http.server, json, os, pathlib, subprocess, sys, tempfile, threading, time
HERE = pathlib.Path(__file__).resolve().parent; WORLD = HERE.parents[2] / "src/world"; sys.path[:0] = [str(HERE), str(WORLD)]; sys.dont_write_bytecode = True
import sandbox
START = pathlib.Path.home() / "kb_data/agents/world/tasks/five-cents/start"; OUT = pathlib.Path.home() / "kb_data/agents/l16/stand"
TASK = next(t["text"] for t in json.loads((WORLD / "out/tasks.json").read_text()) if t["name"] == "five-cents")

def serve(script, think=0):
    seen = []
    class H(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        def log_message(self, *a): pass
        def give(self, body, kind="application/json"):
            self.send_response(200); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        do_HEAD = do_GET = lambda self: self.give(b"{}")
        def do_POST(self):
            q = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
            if "count_tokens" in self.path: return self.give(b'{"input_tokens": 100}')
            if "/messages" not in self.path: return self.give(b"{}")
            seen.append(q); time.sleep(think); n = sum(m["role"] == "assistant" for m in q["messages"]); blocks = script(q) if callable(script) else script[n] if n < len(script) else ["(the script is over)"]
            ev = [("message_start", {"message": {"id": f"msg_{len(seen)}", "type": "message", "role": "assistant", "model": q["model"], "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1000, "output_tokens": 1, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}}})]
            for i, b in enumerate(blocks):
                if isinstance(b, str): s, d = {"type": "text", "text": ""}, {"type": "text_delta", "text": b}
                else: s, d = {"type": "tool_use", "id": f"toolu_{n}_{i}", "name": b[0], "input": {}}, {"type": "input_json_delta", "partial_json": json.dumps(b[1])}
                ev += [("content_block_start", {"index": i, "content_block": s}), ("content_block_delta", {"index": i, "delta": d}), ("content_block_stop", {"index": i})]
            ev += [("message_delta", {"delta": {"stop_reason": "tool_use" if any(not isinstance(b, str) for b in blocks) else "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 50}}), ("message_stop", {})]
            self.give("".join(f"event: {k}\ndata: {json.dumps({'type': k, **v})}\n\n" for k, v in ev).encode(), "text/event-stream")
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, seen

class No(http.server.BaseHTTPRequestHandler):      # refuses every request
    def log_message(self, *a): pass
    protocol_version = "HTTP/1.1"; do_GET = do_HEAD = lambda self: self.send_error(404)
    def do_POST(self): self.rfile.read(int(self.headers["Content-Length"])); b = b'{"type":"error","error":{"type":"invalid_request_error","message":"not a valid request"}}'; self.send_response(400); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

def room(note=True):
    """A copy of kiosk, and an empty folder in the place of the home folder's .claude."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="kiosk_")); p = sandbox.copy_project(START, tmp); (tmp / "config").mkdir(); (tmp / "home").mkdir()
    return tmp, p

def env_for(server, tmp, wire, **more):
    return {"HOME": str(tmp / "home"), "PATH": os.environ["PATH"], "LANG": "C.UTF-8", **{k: os.environ[k] for k in ("XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS") if k in os.environ}, "CLAUDE_CONFIG_DIR": str(tmp / "config"), "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_port}", "ANTHROPIC_API_KEY": "no-key",
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "STAND_IN": "1", "WIRE_LOG": str(wire), **more}

def run(program, script, tmp, p, wire, options={}, **more):
    s, seen = serve(script); wire.unlink(missing_ok=True)
    q = subprocess.run([sys.executable, "-B", str(HERE / "record.py"), program, str(p), TASK], cwd=p, env=env_for(s, tmp, wire, OPTIONS=json.dumps(options), **more), capture_output=True, text=True, timeout=120)
    s.shutdown(); return q, seen

MEND = [[["mcp__kiosk__read_file", {"path": "kiosk/money.py"}]], [["mcp__kiosk__edit_file", {"path": "kiosk/money.py", "old": "{euros}.{rest}\"", "new": "{euros}.{rest:02}\""}]], [["mcp__kiosk__run_command", {"command": "python3 -m unittest"}]], ["Repaired."]]
if __name__ == "__main__":
    tmp, p = room(); q, seen = run("mend.py", MEND, tmp, p, OUT / "try.wire"); print(q.returncode, q.stdout, q.stderr[-2000:]); print(len(seen))
    for r in seen: print(r["model"], [m["role"] for m in r["messages"]], [t["name"] for t in r.get("tools", [])], json.dumps(r.get("system"))[:900])
