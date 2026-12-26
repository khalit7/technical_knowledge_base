"""A small server between a library and the model: writes down every request as the library sent it, and sets the sampling values alike for all.
A library gets the address http://127.0.0.1:<port>/<id>/v1. backend(body) -> (status, answer) is the real server or a script (stand-in)."""
import http.server, json, threading, time, urllib.error, urllib.request


def real(server):
    def ask(body):
        q = urllib.request.Request(server + "/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
        try: return 200, json.load(urllib.request.urlopen(q, timeout=900))
        except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b"{}")
    return ask


def raw(server):
    """For finch's own loop: a server that has a reader of calls takes the calls out of the text, even with tool_choice "none". So ask for the numbers of the tokens and turn them back into the text that the model wrote."""
    ask = real(server); root = server.removesuffix("/v1")
    def back(body):
        status, a = ask({**body, "return_token_ids": True})
        if status == 200:
            c = a["choices"][0]; q = urllib.request.Request(root + "/detokenize", json.dumps({"model": body["model"], "tokens": c.pop("token_ids")}).encode(), {"Content-Type": "application/json"})
            c["message"]["content"] = json.load(urllib.request.urlopen(q, timeout=60))["prompt"].removesuffix("<|im_end|>")
        return status, a
    return back


def loose(server):
    """A server that does not read the field "strict": the field is taken out of every tool."""
    ask = real(server)
    return lambda body: ask({**body, "tools": [{**t, "function": {k: v for k, v in t["function"].items() if k != "strict"}} for t in body.get("tools", [])]})


def scripted(replies):
    """A stand-in for the model. replies(n, body) -> {"text": str} or {"calls": [(name, args), ...], "text": ...} for the n-th request (from 0)."""
    count = [0]
    def ask(body):
        n = count[0]; count[0] += 1; r = replies(n, body); m = {"role": "assistant", "content": r.get("text")}
        if r.get("calls"): m["tool_calls"] = [{"id": f"call_{n}_{i}", "type": "function", "function": {"name": a, "arguments": b if isinstance(b, str) else json.dumps(b)}} for i, (a, b) in enumerate(r["calls"])]
        return 200, {"id": f"r{n}", "object": "chat.completion", "created": 0, "model": "stand-in", "choices": [{"index": 0, "message": m, "finish_reason": "tool_calls" if r.get("calls") else "stop"}],
                     "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}}
    return ask


class Proxy:
    def __init__(self, backend=None):
        self.runs, me = {}, self
        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def log_message(self, *a): pass
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); run = me.runs[self.path.split("/")[1]]; t = time.time()
                sent = {**body, **run["force"]}; [sent.pop(k, None) for k in run["drop"]]; [sent.pop(k, None) for k in ("max_completion_tokens",) if "max_tokens" in run["force"]]
                try: status, answer = run["backend"](sent)
                except Exception as e: status, answer = 500, {"error": {"message": f"{type(e).__name__}: {e}"}}
                run["log"].append({"path": self.path.split("/", 2)[2], "request": body, "status": status, "answer": answer, "seconds": round(time.time() - t, 2)})
                raw = json.dumps(answer).encode(); self.send_response(status); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)
        class S(http.server.ThreadingHTTPServer): request_queue_size = 128; daemon_threads = True
        self.server = S(("127.0.0.1", 0), H); self.port = self.server.server_address[1]; self.backend = backend; threading.Thread(target=self.server.serve_forever, daemon=True).start()
    def new(self, key, backend=None, force=None, drop=()):
        self.runs[key] = {"log": [], "force": force or {}, "drop": drop, "backend": backend or self.backend}; return f"http://127.0.0.1:{self.port}/{key}/v1", self.runs[key]["log"]
