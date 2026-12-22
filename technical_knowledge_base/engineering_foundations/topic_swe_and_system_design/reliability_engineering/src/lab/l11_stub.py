"""The model stub with three more faults. POST /lab/extra {"gap_ms": 60000} makes it pause that long between two tokens.
extra_ms: new requests wait extra_ms before their first token, as behind a provider's queue
that has grown; replies already under way are not touched. status:
answer every chat request with that status. Set with POST /lab/extra {"extra_ms": 20000}. (A latency toxic
in Toxiproxy cannot do this cleanly: it also delays the streams under way, and removing it waits on every open one.)"""
import stub

EXTRA = {"extra_ms": 0.0, "gap_ms": 0.0, "status": 0}
plain = stub.timings


def timings(users):
    first, per_token = plain(users)
    return first + EXTRA["extra_ms"], per_token + EXTRA["gap_ms"]


stub.timings = timings
app = stub.app


@app.post("/lab/extra")
async def extra(body: dict):
    EXTRA.update({k: float(body.get(k, 0)) for k in EXTRA})
    return EXTRA


async def front(scope, receive, send):
    if EXTRA["status"] and scope.get("path") == "/v1/chat/completions":
        await send({"type": "http.response.start", "status": int(EXTRA["status"]), "headers": [(b"content-length", b"2")]})
        return await send({"type": "http.response.body", "body": b"{}"})
    await stub.app(scope, receive, send)


app = front
