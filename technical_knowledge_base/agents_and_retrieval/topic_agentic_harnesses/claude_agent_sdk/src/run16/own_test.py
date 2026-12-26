"""own.py with a stand-in for finch's model that gives the four replies of the recorded five-cents run (world/out/tiny.json). Writes OUT/own.json"""
import http.server, json, shutil, subprocess, sys, threading
from stand import HERE, OUT, TASK, WORLD, room
R = json.loads((WORLD / "out/tiny.json").read_text())["replies"]; seen = []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"])))); r = R[len(seen) - 1]
        b = json.dumps({"choices": [{"message": {"content": r["text"]}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 1, "completion_tokens": 1}}).encode(); self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
server = http.server.HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=server.serve_forever, daemon=True).start(); tmp, p = room()
code = f"import sys, runpy; sys.path[:0] = [{str(WORLD)!r}]; import finch; finch.Settings.__init__.__defaults__; D = finch.Settings; finch.Settings = lambda: D(server='http://127.0.0.1:{server.server_port}/v1'); sys.argv = ['own.py', {str(p)!r}, {TASK!r}]; runpy.run_path({str(HERE / 'own.py')!r}, run_name='__main__')"
q = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True); out = {"printed": q.stdout, "errors": q.stderr[-500:], "replies": len(seen), "changed": "02}" in (p / "kiosk/money.py").read_text()}
json.dump(out, open(OUT / "own.json", "w"), indent=1); shutil.rmtree(tmp); print(out)
