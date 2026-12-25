"""A stand-in for the model server: fixed replies, to test run8.py and hold.sh without a card. usage: python3 standin.py <port>"""
import json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
def call(n, **a): return f"<tool_call>\n<function={n}>\n" + "".join(f"<parameter={k}>\n{v}\n</parameter>\n" for k, v in a.items()) + "</function>\n</tool_call>"
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self): self.send_response(200); self.end_headers()
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); m = b["messages"]; last = m[-1]["content"]; names = [t["function"]["name"] for t in b.get("tools", [])]; open("/tmp/claude-1000/s/037688272088/scratchpad/standin.jsonl", "a").write(json.dumps(b) + "\n")
        n = sum(x["role"] == "assistant" for x in m)
        if names == ["read_file"]: r = call("read_file", path="kiosk/money.py") + "\n" + call("read_file", path="RULES.md")
        elif names == ["edit_file"]: r = call("edit_file", path="kiosk/money.py", old="{rest}", new="{rest:02d}")
        elif "no plan yet" in last or ("update_plan" in names and n == 0): r = call("update_plan", plan="[ ] read\n[ ] change\n[ ] test")
        elif n < b["seed"] % 100 - 19: r = call("run_command", command="ls")
        else: r = "Done."
        out = json.dumps({"choices": [{"message": {"content": r}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 10, "completion_tokens": 5}}).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
