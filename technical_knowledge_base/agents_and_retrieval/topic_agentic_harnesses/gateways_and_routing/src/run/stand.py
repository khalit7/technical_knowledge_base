"""Stand-in for a provider of models: it plays the replies of one recorded finch run, or fails on request. No model, no graphics card.
usage: python3 -B stand.py NAME PORT LOGFILE        OpenAI's form on /v1/chat/completions, Anthropic's on /v1/messages, control on /__set
Which reply? The number of assistant messages in the request, plus one. (A request whose messages do not come from the record gets a canned reply.)
Tokens: the counts of the record. "cached" is this server's own memory: the last question that IT answered in this run (whole tokens, no blocks). Its own reply is new text when it comes back in the next question, as in the table for conversations at platform.claude.com/docs/en/build-with-claude/prompt-caching (read 26 December 2026).
/__set {"record": path, "tag": text, "delay": seconds, "plan": {"4": ["503", "ok"]}, "always": "ok"}   plan: what to do with the 1st, 2nd ... request for reply 4.
Behaviours: ok | 503 | 429 | hang:S (answers after S seconds) | cut (breaks off in the middle of the reply, streamed or not)"""
import http.server, json, sys, threading, time
NAME, PORT, LOG = sys.argv[1], int(sys.argv[2]), sys.argv[3]
lock = threading.Lock(); S = {"replies": [], "tag": "", "delay": 0.0, "plan": {}, "always": "ok", "known": 0}
def load(path): return [r for r in map(json.loads, open(path)) if r["kind"] == "model"]
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def send(self, status, data):
        data = json.dumps(data).encode(); self.send_response(status); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self): self.send(200, {"object": "list", "data": [{"id": NAME, "object": "model"}]})
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)); body = json.loads(raw)
        if self.path == "/__set":
            with lock:
                S.update({"tag": "", "delay": 0.0, "plan": {}, "always": "ok", "known": 0, **body}); S["replies"] = load(body["record"]) if body.get("record") else []
            return self.send(200, {})
        t0 = time.time(); msgs = body.get("messages") or []; n = 1 + sum(m.get("role") == "assistant" for m in msgs); marks = raw.count(b'"cache_control"')
        with lock:
            plan = S["plan"].get(str(n)); do = plan.pop(0) if plan else S["always"]
            r = S["replies"][n - 1] if n <= len(S["replies"]) else {"text": f"[canned reply of {NAME}]", "tokens_in": 40, "tokens_out": 8}
            known = min(S["known"], r["tokens_in"]); tag, delay = S["tag"], S["delay"]
        what, _, arg = do.partition(":"); ok = what not in ("503", "429"); status = 200 if ok else int(what); gone = False; anthropic = self.path.startswith("/v1/messages")
        try:
            if not ok: self.send(status, {"error": {"message": f"{NAME}: failure on request", "type": "server_error" if what == "503" else "rate_limit_error"}})
            else:
                if body.get("stream"): self.stream(r["text"], float(delay), what == "cut", anthropic)
                elif what == "cut":
                    data = json.dumps({"choices": [{"message": {"role": "assistant", "content": r["text"]}}]}).encode(); self.send_response(200); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data[:len(data) // 2]); self.close_connection = True; gone = True
                else:
                    time.sleep(float(arg) if what == "hang" else delay)
                    self.send(200, {"id": f"msg_{NAME}", "type": "message", "role": "assistant", "model": body["model"], "content": [{"type": "text", "text": r["text"]}], "stop_reason": "end_turn", "stop_sequence": None, "usage": {"input_tokens": r["tokens_in"] - known, "cache_read_input_tokens": known, "cache_creation_input_tokens": 0, "output_tokens": r["tokens_out"]}} if anthropic else
                        {"id": NAME, "object": "chat.completion", "created": int(t0), "model": body["model"], "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": r["text"]}}],
                         "usage": {"prompt_tokens": r["tokens_in"], "completion_tokens": r["tokens_out"], "total_tokens": r["tokens_in"] + r["tokens_out"], "prompt_tokens_details": {"cached_tokens": known}}})
                if not gone:
                  with lock: S["known"] = max(S["known"], r["tokens_in"])
        except (BrokenPipeError, ConnectionResetError): gone = True
        with lock: open(LOG, "a").write(json.dumps({"server": NAME, "tag": tag, "reply": n, "did": do, "status": status, "caller gone": gone, "t0": round(t0, 3), "t1": round(time.time(), 3), "path": self.path, "key": (self.headers.get("Authorization") or self.headers.get("x-api-key") or "")[-12:], "tokens_in": r["tokens_in"] if ok else 0, "cached": known if ok else 0, "tokens_out": r["tokens_out"] if ok else 0, "marks": marks, "ends": str((msgs or [{}])[-1].get("content"))[-60:]}) + "\n")
    def stream(self, text, delay, cut, anthropic):
        """Twelve pieces, spread over `delay` seconds, as server-sent events."""
        self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Connection", "close"); self.end_headers(); self.close_connection = True
        size = max(1, -(-len(text) // 12)); parts = [text[i:i + size] for i in range(0, len(text), size)]
        ev = lambda d, name=None: (self.wfile.write(((f"event: {name}\n" if name else "") + "data: " + (d if isinstance(d, str) else json.dumps(d)) + "\n\n").encode()), self.wfile.flush())
        for i, p in enumerate(parts):
            time.sleep(delay / len(parts))
            if cut and i == len(parts) // 2: return
            ev({"id": NAME, "object": "chat.completion.chunk", "created": 0, "model": NAME, "choices": [{"index": 0, "delta": {"content": p, **({"role": "assistant"} if i == 0 else {})}, "finish_reason": None}]})
        ev({"id": NAME, "object": "chat.completion.chunk", "created": 0, "model": NAME, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}); ev("[DONE]")
if __name__ == "__main__": http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
