# How many blocking 100 ms handlers run between two I/O polls of asyncio's loop, at 50 requests a second.
import asyncio, time, random, selectors
ran = 0; batches = []
class S(selectors.DefaultSelector):
    def select(self, timeout=None):
        global ran
        if ran: batches.append(ran); ran = 0
        return super().select(timeout)
async def handle(r, w):
    global ran
    await r.readline(); time.sleep(0.1); ran += 1   # blocking call on the loop
    w.write(b"ok\n"); await w.drain(); w.close()
async def client(port, t):
    await asyncio.sleep(t)
    try:
        r, w = await asyncio.open_connection("127.0.0.1", port); w.write(b"x\n"); await w.drain(); await r.readline(); w.close()
    except Exception: pass
def main():
    loop = asyncio.SelectorEventLoop(S()); asyncio.set_event_loop(loop)
    srv = loop.run_until_complete(asyncio.start_server(handle, "127.0.0.1", 0, backlog=2048))
    port = srv.sockets[0].getsockname()[1]
    import threading, socket
    def gen():
        random.seed(1); t0 = time.time(); t = 0
        while t < 6:
            t += random.expovariate(50); time.sleep(max(0, t0 + t - time.time()))
            def one():
                try:
                    s = socket.create_connection(("127.0.0.1", port)); s.sendall(b"x\n"); s.recv(10); s.close()
                except Exception: pass
            threading.Thread(target=one, daemon=True).start()
    threading.Thread(target=gen, daemon=True).start()
    loop.run_until_complete(asyncio.sleep(12))
    print("handlers run between successive polls:", batches[:15])
main()
