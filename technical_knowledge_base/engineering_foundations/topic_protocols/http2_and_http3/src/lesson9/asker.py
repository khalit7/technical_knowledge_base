"""Asks questions over one version of HTTP and notes when each answer is complete.   python asker.py h1|h2|h3 JOB [connections]
Runs on the laptop. It opens its connection(s), fetches 100,000 bytes over each so that their windows have grown (lesson 3), prints "ready",
waits for a line on its input, and only then sends the requests of the job. The clock starts there. Prints one JSON object.
JOB: twenty (20 questions) | sky_health (one question, right behind it GET /health) | three (3 questions, answered word by word) | N (a number of questions)"""
import asyncio, http.client, json, socket, ssl, sys, threading, time

kind, job, conns = sys.argv[1], sys.argv[2], int((sys.argv[3:] or [1])[0])
ASK = lambda **more: ("POST", "/v1/messages", json.dumps({"question": "What colour is the sky?", **more}, separators=(",", ":")).encode())
JOBS = {"sky_health": [ASK(), ("GET", "/health", b"")], "three": [ASK(stream=True)] * 3, "twenty": [ASK()] * 20}
todo = JOBS.get(job) or [ASK()] * int(job)
done, log, t0 = {}, [], 0.0                              # question number: ms until its answer was complete; what arrived, piece by piece
ms = lambda: round((time.perf_counter() - t0) * 1000, 1)


def go():
    global t0
    print("ready", flush=True); sys.stdin.readline(); t0 = time.perf_counter()


def http1():
    ctx = ssl.create_default_context(); C = [http.client.HTTPSConnection("chat.test", context=ctx) for _ in range(conns)]
    left = list(enumerate(todo)); lock = threading.Lock()
    def warm(c):
        c.request("GET", "/files/notes.txt"); c.getresponse().read(); c.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    def work(c):
        while True:
            with lock:
                if not left: return
                n, (m, p, body) = left.pop(0)
            c.request(m, p, body or None, {"content-type": "application/json"} if body else {}); c.getresponse().read(); done[n] = ms()
    def all_at_once(f):
        W = [threading.Thread(target=f, args=(c,)) for c in C]; [w.start() for w in W]; [w.join() for w in W]
    all_at_once(warm); go(); all_at_once(work)


def http2():
    import h2.config, h2.connection, h2.events
    ctx = ssl.create_default_context(); ctx.set_alpn_protocols(["h2"])
    s = ctx.wrap_socket(socket.create_connection(("chat.test", 443)), server_hostname="chat.test"); s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    c = h2.connection.H2Connection(h2.config.H2Configuration(header_encoding="utf-8")); c.initiate_connection(); c.increment_flow_control_window(1 << 24); c.update_settings({4: 1 << 24})
    name, raw = {}, b""
    def send(n, m, p, body):
        i = c.get_next_available_stream_id(); name[i] = n
        c.send_headers(i, [(":method", m), (":scheme", "https"), (":authority", "chat.test"), (":path", p)] + ([("content-type", "application/json")] if body else []), end_stream=not body)
        if body: c.send_data(i, body, end_stream=True)
    def until(n):
        nonlocal raw
        while n:
            d = s.recv(65536); raw += d
            while len(raw) >= 9 and len(raw) >= 9 + int.from_bytes(raw[:3], "big"):          # the frames as they arrive: 3 bytes length, 1 kind, 1 flags, 4 number
                L = int.from_bytes(raw[:3], "big"); f, raw = raw[:9 + L], raw[9 + L:]
                log.append([ms(), int.from_bytes(f[5:9], "big"), f[3], f[4], L, f[9:].decode("latin1") if f[3] == 0 and L < 400 else ""])
            for e in c.receive_data(d):
                if isinstance(e, h2.events.DataReceived): c.acknowledge_received_data(e.flow_controlled_length, e.stream_id)
                if isinstance(e, h2.events.StreamEnded): done[name[e.stream_id]] = ms(); n -= 1
            s.sendall(c.data_to_send())
    send(-1, "GET", "/files/notes.txt", b""); s.sendall(c.data_to_send()); until(1); done.clear(); log.clear(); go()
    for n, q in enumerate(todo): send(n, *q)
    s.sendall(c.data_to_send()); until(len(todo))


def http3():
    from aioquic.asyncio import connect
    from aioquic.asyncio.protocol import QuicConnectionProtocol
    from aioquic.h3.connection import H3_ALPN, H3Connection
    from aioquic.h3.events import DataReceived, HeadersReceived
    from aioquic.quic.configuration import QuicConfiguration
    class P(QuicConnectionProtocol):
        def __init__(s, *a, **k): super().__init__(*a, **k); s.h, s.wait = H3Connection(s._quic), {}
        def quic_event_received(s, e):
            for x in s.h.handle_event(e):
                if isinstance(x, (DataReceived, HeadersReceived)): log.append([ms(), x.stream_id, "data" if isinstance(x, DataReceived) else "headers", len(x.data) if isinstance(x, DataReceived) else 0])
                if isinstance(x, DataReceived) and x.stream_ended:
                    n, f = s.wait.pop(x.stream_id); done[n] = ms(); f.set_result(1)
        def ask(s, n, m, p, body):
            i = s._quic.get_next_available_stream_id(); f = asyncio.get_running_loop().create_future(); s.wait[i] = (n, f)
            s.h.send_headers(i, [(b":method", m.encode()), (b":scheme", b"https"), (b":authority", b"chat.test"), (b":path", p.encode())] + ([(b"content-type", b"application/json")] if body else []), not body)
            if body: s.h.send_data(i, body, True)
            return f
    async def main():
        async with connect("chat.test", 443, configuration=QuicConfiguration(is_client=True, alpn_protocols=H3_ALPN, cafile="/run/world/pki/root.pem"), create_protocol=P) as c:
            f = c.ask(-1, "GET", "/files/notes.txt", b""); c.transmit(); await f; done.clear(); log.clear()
            await asyncio.sleep(.2); go()
            F = [c.ask(n, *q) for n, q in enumerate(todo)]; c.transmit(); await asyncio.gather(*F)
    asyncio.run(main())


{"h1": http1, "h2": http2, "h3": http3}[kind]()
print(json.dumps({"done": [done[n] for n in range(len(todo))], "log": log}))
