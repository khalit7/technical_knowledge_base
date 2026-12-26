"""httpx over HTTP/2: an answer of 1 or 30 million bytes is opened and not read; then a request for 100,000 bytes.   python unread.py small|big open|closed|own
open: the first answer is still open; closed: it was closed unread; own: it had a client of its own, and that client was closed. In the first two the second request goes over the same connection."""
import json, sys, time
import httpx

size, how = sys.argv[1:]
new = lambda: httpx.Client(base_url="https://chat.test", http2=True)             # httpx's own 5 s of patience
client = new(); client.get("/health"); other = new() if how == "own" else client
with other.stream("GET", "/big/" + size) as answer:                             # opened, not read
    time.sleep(1); n = answer.headers["content-length"]
    if how == "closed": answer.close()
    if how == "own": other.close()
    start = time.perf_counter()
    try: said = f"{len(client.get('/files/notes.txt').content)} bytes"
    except httpx.ReadTimeout: said = "ReadTimeout"
    print(json.dumps([size, n, said, round((time.perf_counter() - start) * 1000), how, [str(c) for c in client._transport._pool.connections]]))
