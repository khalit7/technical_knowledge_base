"""Twenty questions at once with httpx over HTTP/2, twice on one connection, with a log of every write and every read: when, how many bytes, and the HTTP/2 frames in it as [kind, number, length, marks].
Changes nothing in what is sent: it only looks at what the library h2 hands over."""
import asyncio, json, sys, time
import httpx, h2.connection as hc

log, start = [], 0.0
send, receive = hc.H2Connection.data_to_send, hc.H2Connection.receive_data
def frames(b):
    out, i = [], 24 if b[:3] == b"PRI" else 0                            # a connection begins with a fixed text of 24 bytes
    while i + 9 <= len(b): n = int.from_bytes(b[i:i + 3], "big"); out.append([b[i + 3], int.from_bytes(b[i + 5:i + 9], "big"), n, b[i + 4]]); i += 9 + n
    return out
def note(way, b): b and log.append([round((time.perf_counter() - start) * 1000, 1), way, len(b), frames(b)])
def sending(self, amount=None): b = send(self, amount); note("sent", b); return b
def receiving(self, b): note("got", b); return receive(self, b)
hc.H2Connection.data_to_send, hc.H2Connection.receive_data = sending, receiving

async def main():
    global start
    async with httpx.AsyncClient(base_url="https://chat.test", http2=True) as client:
        for _ in range(2):
            print("ready", flush=True); sys.stdin.readline(); log.clear(); start = time.perf_counter()
            await asyncio.gather(*[client.post("/v1/messages", json={"question": "What colour is the sky?"}) for _ in range(20)])
            print(json.dumps([round((time.perf_counter() - start) * 1000), log]), flush=True)

asyncio.run(main())
