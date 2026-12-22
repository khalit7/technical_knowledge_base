"""fl_router.py: lesson 12's router, one small aiohttp process in front of the replicas (OpenAI-style /v1/completions, streamed).

  python fl_router.py --port 8000 --replicas 8011,8012 --policy score [--w 100] [--blocks 3695]
Policies (all skip a replica that is down or draining):
  rr      the next replica in turn
  busy    the fewest requests in flight; ties at random
  cache   the longest cached start of the prompt; no match, or a tie: the fewest in flight
  score   the lowest cost = prompt tokens the replica would still have to read + w x its requests in flight
What the router knows about a replica's cache is its own note, not the engine's: for each replica the 64-token blocks (a hash
chain, as vLLM names them, lesson 4) of the prompts it sent there and of the answers that came back, the least recently used
dropped beyond `blocks`. A replica is dead after a refused connection or two failed health checks (one a second); it comes
back when /health answers. A request that fails before its first byte is sent once more, to another replica; one that fails
after it is cut (the user sees half an answer): nothing here can finish it.
Admin: POST /admin/policy {"policy":..,"w":..}, /admin/drain {"port":..}, /admin/add {"port":..}, /admin/reset; GET /admin/state.
"""
import argparse, asyncio, collections, json, random, time
from aiohttp import web, ClientSession, ClientTimeout, TCPConnector

BLOCK = 64


class Replica:
    def __init__(self, port, cap):
        self.port, self.cap, self.up, self.draining, self.inflight, self.fails = port, cap, False, False, 0, 0
        self.blocks = collections.OrderedDict(); self.sent = 0

    def match(self, chain):
        n = 0
        for h in chain:
            if h not in self.blocks:
                break
            n += 1
        return n

    def note(self, chain):
        for h in reversed(chain):               # the start of a prompt is the most recently used, as in vLLM's free queue
            self.blocks[h] = 1; self.blocks.move_to_end(h)
        while len(self.blocks) > self.cap:
            self.blocks.popitem(last=False)


def chain_of(ids):
    h, out = 0, []
    for i in range(0, len(ids) - len(ids) % BLOCK, BLOCK):
        h = hash((h, tuple(ids[i:i + BLOCK]))); out.append(h)
    return out


class Router:
    def __init__(self, a):
        self.a, self.policy, self.w, self.turn = a, a.policy, a.w, 0
        self.R = [Replica(int(p), a.blocks) for p in a.replicas.split(",")]
        self.log, self.rng = [], random.Random(12)

    def live(self, skip=()):
        return [r for r in self.R if r.up and not r.draining and r not in skip]

    def choose(self, ids, chain, skip=()):
        L = self.live(skip)
        if not L:
            return None, 0
        m = {r.port: min(r.match(chain) * BLOCK, len(ids) - 1) for r in L} if self.policy in ("cache", "score") else {r.port: 0 for r in L}
        if self.policy == "rr":
            r = L[self.turn % len(L)]; self.turn += 1
        elif self.policy == "busy":
            r = min(L, key=lambda r: (r.inflight, self.rng.random()))
        elif self.policy == "cache":
            r = min(L, key=lambda r: (-m[r.port], r.inflight, self.rng.random()))
        else:
            r = min(L, key=lambda r: (len(ids) - m[r.port] + self.w * r.inflight, self.rng.random()))
        return r, m[r.port]

    async def health(self, app):
        async def loop():
            while True:
                for r in self.R:
                    try:
                        async with self.s.get(f"http://127.0.0.1:{r.port}/health", timeout=ClientTimeout(total=1)) as x:
                            ok = x.status == 200
                    except Exception:
                        ok = False
                    if ok:
                        if not r.up:
                            r.blocks.clear()          # a new process: an empty cache
                        r.up, r.fails = True, 0
                    else:
                        r.fails += 1
                        if r.fails >= 2:
                            r.up = False
                await asyncio.sleep(1)
        self.s = ClientSession(connector=TCPConnector(limit=0), timeout=ClientTimeout(total=None, sock_connect=2))
        t = asyncio.create_task(loop()); yield
        t.cancel(); await self.s.close()

    async def complete(self, req):
        t0 = time.perf_counter()
        raw = await req.read(); body = json.loads(raw); ids = body["prompt"]
        chain = chain_of(ids) if self.policy in ("cache", "score") else []
        tried, first, out = [], None, None
        while True:
            r, matched = self.choose(ids, chain, tried)
            if r is None:
                self.log.append({"port": None, "tries": len(tried)})
                return web.json_response({"error": "no replica"}, status=503) if out is None else out
            tried.append(r); r.inflight += 1; r.sent += 1
            if chain:
                r.note(chain)
            t1 = time.perf_counter()
            try:
                async with self.s.post(f"http://127.0.0.1:{r.port}/v1/completions", data=raw, headers={"Content-Type": "application/json"}) as up:
                    if up.status != 200:
                        raise ConnectionError(up.status)
                    async for piece in up.content.iter_any():
                        if out is None:
                            out = web.StreamResponse(headers={"Content-Type": "text/event-stream", "X-Replica": str(r.port)})
                            await out.prepare(req); first = time.perf_counter()
                        await out.write(piece)
                if out is None:
                    raise ConnectionError("empty")
                await out.write_eof()
                self.log.append({"port": r.port, "tries": len(tried), "matched": matched, "prompt": len(ids), "decide_ms": (t1 - t0) * 1e3})
                return out
            except asyncio.CancelledError:
                raise
            except Exception as e:
                if isinstance(e, ConnectionResetError) and (req.transport is None or req.transport.is_closing()):
                    raise                               # the client left: not the replica's fault
                r.fails += 1
                if "refused" in repr(e).lower() or "Cannot connect" in str(e):
                    r.up = False
                if out is not None:                     # bytes already sent: the stream is cut
                    self.log.append({"port": r.port, "tries": len(tried), "cut": True})
                    if req.transport:
                        req.transport.close()
                    return out
            finally:
                r.inflight -= 1

    async def admin(self, req):
        what = req.match_info["what"]; b = json.loads(await req.read() or b"{}")
        if what == "policy":
            self.policy, self.w, self.turn = b["policy"], b.get("w", self.w), 0
        elif what == "reset":
            self.log = []
            for r in self.R:
                r.blocks.clear(); r.sent = 0
        elif what in ("drain", "undrain"):
            for r in self.R:
                if r.port == b["port"]:
                    r.draining = what == "drain"
        elif what == "add":
            if b["port"] not in [r.port for r in self.R]:
                self.R.append(Replica(b["port"], self.a.blocks))
            for r in self.R:
                if r.port == b["port"]:
                    r.up, r.draining, r.fails = True, False, 0; r.blocks.clear()
        return web.json_response({"policy": self.policy, "w": self.w, "replicas": [{"port": r.port, "up": r.up, "draining": r.draining, "inflight": r.inflight, "sent": r.sent, "blocks": len(r.blocks)} for r in self.R], "log": self.log if what == "log" else len(self.log)})


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--port", type=int, default=8000); p.add_argument("--replicas", default="8011,8012")
    p.add_argument("--policy", default="rr"); p.add_argument("--w", type=float, default=100); p.add_argument("--blocks", type=int, default=3695)
    a = p.parse_args(); R = Router(a); app = web.Application(client_max_size=2**26)
    app.cleanup_ctx.append(R.health); app.router.add_post("/v1/completions", R.complete)
    app.router.add_route("*", "/admin/{what}", R.admin)
    web.run_app(app, host="127.0.0.1", port=a.port, print=None, access_log=None)
