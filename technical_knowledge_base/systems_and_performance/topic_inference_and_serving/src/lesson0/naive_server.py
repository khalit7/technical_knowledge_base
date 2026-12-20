"""naive_server.py: lesson 0's naive server, the first one anybody writes: Hugging Face transformers' generate() on the
7B behind an OpenAI-style HTTP endpoint, one request at a time, with streaming. Instrumented: every part of a request's
trip is timed on the server and returned in a last event before [DONE] ("x_timing").

  ~/kb_data/inference/venv/bin/python naive_server.py --port 8021        (started and stopped by l0_runs.py, by its pid)

Endpoints: POST /v1/chat/completions ({"messages": [...]}), POST /v1/completions ({"prompt": [token ids]}),
GET /health. Fields used: max_tokens, ignore_eos, stream (always streams). Greedy decoding, repetition penalty 1.0.

How it serves: the web server (aiohttp, one asyncio loop) accepts every connection at once, applies the chat template,
tokenizes, and puts the request in a queue; ONE worker thread takes requests from the queue one after another and runs
model.generate() for each, handing every new token back to the web server, which detokenizes it and streams it as a
server-sent event. A second request that arrives while the first is generating waits in the queue: nothing else is
possible with generate(), which runs one batch from start to end.
"""
import argparse, asyncio, json, os, queue, sys, threading, time
import torch
from aiohttp import web
from transformers import AutoModelForCausalLM, AutoTokenizer

NAME, REV = "Qwen/Qwen2.5-7B-Instruct", "a09a35458c702b33eeacc393d103063234e8bc28"
torch.set_num_threads(8)
tok = AutoTokenizer.from_pretrained(NAME, revision=REV)
EOS = {tok.convert_tokens_to_ids("<|im_end|>"), tok.convert_tokens_to_ids("<|endoftext|>")}
jobs = queue.Queue()


class Streamer:
    """generate() calls put() once with the prompt, then once per new token, and end() at the end."""

    def __init__(self, cb):
        self.cb, self.first = cb, True

    def put(self, value):
        if self.first:                                   # the prompt itself: not a new token
            self.first = False
            return
        self.cb(int(value.reshape(-1)[0].item()), time.perf_counter())   # .item() waits for the GPU: the token exists now

    def end(self):
        self.cb(None, time.perf_counter())


def worker(model):
    while True:
        job = jobs.get()
        job["t"]["start"] = time.perf_counter()          # leaves the queue
        ids = torch.tensor([job["ids"]], device="cuda")
        kw = dict(max_new_tokens=job["max_new"], do_sample=False, repetition_penalty=1.0, top_k=None, top_p=None,
                  temperature=None, pad_token_id=tok.eos_token_id, streamer=Streamer(job["cb"]))
        if job["ignore_eos"]:
            kw.update(min_new_tokens=job["max_new"])
        with torch.inference_mode():
            model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), **kw)
        job["t"]["gen_done"] = time.perf_counter()


async def handle(request):
    t = {"recv": time.perf_counter()}
    body = await request.json()
    t["parsed"] = time.perf_counter()
    if "messages" in body:                               # chat: template, then tokens
        text = tok.apply_chat_template(body["messages"], add_generation_prompt=True, tokenize=False)
        t["templated"] = time.perf_counter()
        ids = tok(text, add_special_tokens=False)["input_ids"]
        t["tokenized"] = time.perf_counter()
    else:
        ids = body["prompt"]
        t["templated"] = t["tokenized"] = time.perf_counter()
    aio, q = asyncio.get_running_loop(), asyncio.Queue()
    job = {"ids": ids, "max_new": int(body.get("max_tokens", 256)), "ignore_eos": bool(body.get("ignore_eos")), "t": t,
           "cb": lambda tid, tt: aio.call_soon_threadsafe(q.put_nowait, (tid, tt))}
    t["queued"] = time.perf_counter()
    jobs.put(job)
    resp = web.StreamResponse(headers={"Content-Type": "text/event-stream", "Cache-Control": "no-cache"})
    await resp.prepare(request)
    out, sent, tok_times, send_times, detok = [], "", [], [], 0.0
    while True:
        tid, tt = await q.get()
        if tid is None:
            break
        out.append(tid)
        tok_times.append(tt)
        d0 = time.perf_counter()                         # incremental detokenizing: decode all, send what is new
        full = tok.decode([x for x in out if x not in EOS])
        piece = "" if full.endswith("\ufffd") else full[len(sent):]
        if piece:
            sent = full
        detok += time.perf_counter() - d0
        ev = {"object": "chat.completion.chunk", "model": NAME, "choices": [{"index": 0, "delta": {"content": piece}}]}
        await resp.write(b"data: " + json.dumps(ev).encode() + b"\n\n")
        send_times.append(time.perf_counter())
    t["done"] = time.perf_counter()
    rel = {k: round((v - t["recv"]) * 1e3, 3) for k, v in t.items()}
    x = {"x_timing": rel, "prompt_tokens": len(ids), "completion_tokens": len(out),
         "token_ms": [round((v - t["recv"]) * 1e3, 3) for v in tok_times],
         "send_ms": [round((v - t["recv"]) * 1e3, 3) for v in send_times], "detok_ms_total": round(detok * 1e3, 3)}
    await resp.write(b"data: " + json.dumps(x).encode() + b"\n\n")
    await resp.write(b"data: [DONE]\n\n")
    await resp.write_eof()
    return resp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8021)
    a = ap.parse_args()
    model = AutoModelForCausalLM.from_pretrained(NAME, revision=REV, dtype=torch.bfloat16).cuda().eval()
    threading.Thread(target=worker, args=(model,), daemon=True).start()
    app = web.Application()
    app.router.add_post("/v1/chat/completions", handle)
    app.router.add_post("/v1/completions", handle)
    app.router.add_get("/health", lambda r: web.Response(text="ok"))
    web.run_app(app, host="127.0.0.1", port=a.port, print=None)


if __name__ == "__main__":
    main()
