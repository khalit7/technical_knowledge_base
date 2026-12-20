"""serve_http.py: the toy server on the network: an OpenAI-style /v1/completions endpoint with streaming (lesson 0).

  sh ../gpu.sh inf-world ~/kb_data/inference/venv/bin/python serve_http.py --port 8020     (Ctrl-C stops it)
  curl -N localhost:8020/v1/completions -d '{"prompt": "Why is the sky blue?", "max_tokens": 64, "stream": true}'

One thread runs the continuous-batching engine (stage iv) in a loop; the web server (aiohttp, asyncio) turns each HTTP
request into an engine request and streams its tokens back as server-sent events, the format OpenAI's API uses:
  data: {"choices": [{"text": " The", "index": 0, "finish_reason": null}]}  ...  data: [DONE]
A request's life: HTTP in -> chat template -> token ids -> wait in the queue -> prefill -> decode steps -> each token
detokenized (only text that is complete: a token can end inside a multi-byte character) -> streamed -> slot freed.
"""
import argparse, asyncio, json, os, sys, threading, time
import torch
from aiohttp import web
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from model import Qwen2, NAME, REV
import s4_continuous
from transformers import AutoTokenizer

EOS = {151645, 151643}
tok = AutoTokenizer.from_pretrained(NAME, revision=REV)


class Loop(threading.Thread):
    """Steps the engine whenever it has work; sleeps on an event when idle (no busy wait)."""

    def __init__(self, engine):
        super().__init__(daemon=True)
        self.engine, self.lock, self.wake = engine, threading.Lock(), threading.Event()

    def submit(self, prompt_ids, max_new, on_token):
        with self.lock:
            req = self.engine.add(prompt_ids, max_new, on_token)
        self.wake.set()
        return req

    def run(self):
        while True:
            self.wake.wait()
            with self.lock:                           # clear under the lock, so a submit cannot be missed
                if not (self.engine.step() or self.engine.waiting):
                    self.wake.clear()


async def completions(request):
    body = await request.json()
    prompt = body["prompt"]
    if isinstance(prompt, str):                       # text: wrap it as one user turn of the chat template
        text = tok.apply_chat_template([{"role": "user", "content": prompt}], add_generation_prompt=True, tokenize=False)
        prompt = tok(text, add_special_tokens=False)["input_ids"]
    max_new, stream = int(body.get("max_tokens", 128)), bool(body.get("stream", False))
    aio, q = asyncio.get_running_loop(), asyncio.Queue()
    request.app["loop"].submit(prompt, max_new, lambda t: aio.call_soon_threadsafe(q.put_nowait, t))
    ids, sent, t0 = [], "", time.time()

    def new_text(final=False):                        # incremental detokenizing: decode all, send what is new
        nonlocal sent
        full = tok.decode([t for t in ids if t not in EOS])
        if full.endswith("\ufffd") and not final:     # an unfinished multi-byte character: wait for the next token
            return ""
        piece, sent = full[len(sent):], full
        return piece

    resp = None
    if stream:
        resp = web.StreamResponse(headers={"Content-Type": "text/event-stream", "Cache-Control": "no-cache"})
        await resp.prepare(request)
    while True:
        t = await q.get()
        ids.append(t)
        done = t in EOS or len(ids) >= max_new
        if stream:
            ev = {"id": "toy", "object": "text_completion", "created": int(t0), "model": NAME,
                  "choices": [{"index": 0, "text": new_text(done), "finish_reason": ("stop" if t in EOS else "length") if done else None}]}
            await resp.write(b"data: " + json.dumps(ev).encode() + b"\n\n")
        if done:
            break
    usage = {"prompt_tokens": len(prompt), "completion_tokens": len(ids), "total_tokens": len(prompt) + len(ids)}
    if stream:
        await resp.write(b"data: [DONE]\n\n")
        await resp.write_eof()
        return resp
    return web.json_response({"id": "toy", "object": "text_completion", "model": NAME, "usage": usage,
                              "choices": [{"index": 0, "text": tok.decode([t for t in ids if t not in EOS]),
                                           "finish_reason": "stop" if ids[-1] in EOS else "length"}]})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8020)
    ap.add_argument("--slots", type=int, default=64)
    a = ap.parse_args()
    engine = s4_continuous.Engine(Qwen2(torch.bfloat16), max_running=a.slots, max_len=4096, eos=EOS)
    app = web.Application()
    app["loop"] = Loop(engine)
    app["loop"].start()
    app.router.add_post("/v1/completions", completions)
    app.router.add_get("/health", lambda r: web.Response(text="ok"))
    web.run_app(app, host="127.0.0.1", port=a.port)


if __name__ == "__main__":
    main()
