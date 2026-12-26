"""One connection, a request every half second. In between the home's address changes.  python move.py h2|h3   prints: ms, answer after ms (or the error)"""
import asyncio, json, socket, ssl, sys, time
t0 = time.perf_counter(); ms = lambda: round((time.perf_counter() - t0) * 1000)
def h2_():
    import http.client
    c = http.client.HTTPSConnection("chat.test", context=ssl.create_default_context(), timeout=4)
    for k in range(6):
        a = ms()
        try: c.request("GET", "/health"); c.getresponse().read(); print(json.dumps([a, ms() - a]), flush=True)
        except Exception as e: print(json.dumps([a, f"{type(e).__name__}: {e}"]), flush=True); return
        time.sleep(.5)
async def h3_():
    from aioquic.asyncio import connect; from aioquic.asyncio.protocol import QuicConnectionProtocol; from aioquic.h3.connection import H3_ALPN, H3Connection; from aioquic.h3.events import DataReceived, HeadersReceived; from aioquic.quic.configuration import QuicConfiguration
    class P(QuicConnectionProtocol):
        def __init__(s, *a, **k): super().__init__(*a, **k); s.h, s.w = H3Connection(s._quic), {}
        def quic_event_received(s, e):
            for x in s.h.handle_event(e):
                if getattr(x, "stream_ended", False): s.w[x.stream_id].set_result(1)
    async with connect("chat.test", 443, configuration=QuicConfiguration(is_client=True, alpn_protocols=H3_ALPN, cafile="/run/world/pki/root.pem"), create_protocol=P) as p:
        for k in range(6):
            i = p._quic.get_next_available_stream_id(); p.w[i] = asyncio.get_running_loop().create_future(); a = ms()
            p.h.send_headers(i, [(b":method", b"GET"), (b":scheme", b"https"), (b":authority", b"chat.test"), (b":path", b"/health")], True); p.transmit()
            try: await asyncio.wait_for(p.w[i], 4); print(json.dumps([a, ms() - a]), flush=True)
            except Exception as e: print(json.dumps([a, type(e).__name__]), flush=True); return
            await asyncio.sleep(.5)
h2_() if sys.argv[1] == "h1" else asyncio.run(h3_())
