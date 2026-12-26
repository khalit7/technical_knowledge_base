"""Lesson 9: twenty questions at once over HTTP/1.1 (six connections), HTTP/2 and HTTP/3; then again with exactly one packet of the answers lost."""
import statistics, sys
from netw import *
from by_hand import twenty
CLIENT = r'''
import asyncio, http.client, json, socket, ssl, sys, threading, time
N, kind, BODY = 20, sys.argv[1], b'{"question":"What colour is the sky?"}'; ms = lambda: (time.perf_counter() - t0) * 1000; T = []; ctx = ssl.create_default_context()
# each way first fetches a file of 100,000 bytes, so that the connection is open and has grown its window; the clock starts after that
if kind == 'h1':
    C = [http.client.HTTPSConnection('chat.test', context=ctx) for _ in range(6)]; left = list(range(N))
    def warm(c): c.request('GET', '/files/notes.txt'); c.getresponse().read(); c.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    def work(c):
        while True:
            try: left.pop()
            except IndexError: return
            c.request('POST', '/v1/messages', BODY, {'content-type': 'application/json'}); c.getresponse().read(); T.append(ms())
    for f in (warm, work):
        t0 = time.perf_counter(); W = [threading.Thread(target=f, args=(c,)) for c in C]; [t.start() for t in W]; [t.join() for t in W]
if kind == 'h2':
    import h2.config, h2.connection, h2.events
    ctx.set_alpn_protocols(['h2']); s = ctx.wrap_socket(socket.create_connection(('chat.test', 443)), server_hostname='chat.test'); s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    c = h2.connection.H2Connection(h2.config.H2Configuration(header_encoding='utf-8')); c.initiate_connection(); c.increment_flow_control_window(1 << 24)
    H = lambda m, p: [(':method', m), (':scheme', 'https'), (':authority', 'chat.test'), (':path', p)]
    def until(n):
        while n:
            for e in c.receive_data(s.recv(65536)):
                if isinstance(e, h2.events.DataReceived): c.acknowledge_received_data(e.flow_controlled_length, e.stream_id)
                if isinstance(e, h2.events.StreamEnded): n -= 1; T.append(ms())
            s.sendall(c.data_to_send())
    t0 = 0; c.update_settings({4: 1 << 24}); i = c.get_next_available_stream_id(); c.send_headers(i, H('GET', '/files/notes.txt'), end_stream=True); s.sendall(c.data_to_send()); until(1); T.clear()
    t0 = time.perf_counter()
    for _ in range(N): i = c.get_next_available_stream_id(); c.send_headers(i, H('POST', '/v1/messages') + [('content-type', 'application/json')]); c.send_data(i, BODY, end_stream=True)
    s.sendall(c.data_to_send()); until(N)
if kind == 'h3':
    from aioquic.asyncio import connect; from aioquic.asyncio.protocol import QuicConnectionProtocol; from aioquic.h3.connection import H3_ALPN, H3Connection; from aioquic.h3.events import DataReceived; from aioquic.quic.configuration import QuicConfiguration
    class P(QuicConnectionProtocol):
        def __init__(s, *a, **k): super().__init__(*a, **k); s.h, s.wait = H3Connection(s._quic), {}
        def quic_event_received(s, e):
            for x in s.h.handle_event(e):
                if isinstance(x, DataReceived) and x.stream_ended: T.append(ms()); s.wait.pop(x.stream_id).set_result(1)
        def ask(s, m, p, body=b''):
            i = s._quic.get_next_available_stream_id(); s.wait[i] = f = asyncio.get_running_loop().create_future(); s.h.send_headers(i, [(b':method', m), (b':scheme', b'https'), (b':authority', b'chat.test'), (b':path', p), (b'content-type', b'application/json')], not body)
            if body: s.h.send_data(i, body, True)
            return f
    async def main():
        global t0; t0 = 0
        async with connect('chat.test', 443, configuration=QuicConfiguration(is_client=True, alpn_protocols=H3_ALPN, cafile='/run/world/pki/root.pem'), create_protocol=P) as c:
            f = c.ask(b'GET', b'/files/notes.txt'); c.transmit(); await f; T.clear(); t0 = time.perf_counter()
            F = [c.ask(b'POST', b'/v1/messages', BODY) for _ in range(N)]; c.transmit(); await asyncio.gather(*F)
    asyncio.run(main())
print(json.dumps(sorted(round(t) for t in T)))
'''
def go(w, kind):
    cap = w.capture('laptop'); o = w.run('laptop', [PY, '-c', CLIENT, kind]); assert not o.code, str(o); r = cap.stop(); return json.loads(o.out), r
def big_down(rows): return [r for r in rows if r['frm'] == 'front' and r['bytes'] >= 100]
if __name__ == '__main__':
    head(9, 'twenty questions at once'); H = twenty()
    with World('front', 'app') as w:
        w.model(first_ms=60, gap_ms=10); w.run('laptop', 'dig chat.test'); print(f'the model needs {H["one answer takes"]} ms for a whole answer. By hand: HTTP/1.1 {H["HTTP/1.1, rounds"]} rounds, {H["HTTP/1.1, ms"]} ms; HTTP/2 and HTTP/3 {H["HTTP/2, ms"]} ms\n'); go(w, 'h2')
        for kind, name in (('h1', 'HTTP/1.1'), ('h2', 'HTTP/2'), ('h3', 'HTTP/3')):
            o, r = go(w, kind); conns = len({(x['sport']) for x in r if x['frm'] == 'laptop' and x.get('dport') == 443}); end = [x['t'] for x in r if x['frm'] == 'front' and x['bytes'] >= 100][-1]
            print(f'{name:<9} {conns} connection(s)   answers after {o} ms')
            if kind == 'h1': continue
            n = next(i for i, x in enumerate(big_down(r)) if x['t'] > end - (o[-1] - o[0]) - 30) + 1            # the first packet with an answer
            w.drop_nth(n, 'down', proto='udp' if kind == 'h3' else 'tcp'); q, r2 = go(w, kind); lost = w.dropped(); w.mend()
            print(f'{"":<9} {lost} packet lost, the first with an answer: {q} ms; late: {sum(b > a + 40 for a, b in zip([o[0]] * 20, q))} of 20')
