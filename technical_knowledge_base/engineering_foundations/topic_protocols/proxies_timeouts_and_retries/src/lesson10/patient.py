import httpx, random, time

client = httpx.Client(base_url="http://chat.test", timeout=httpx.Timeout(120, connect=5))
LATER = {429, 500, 502, 503, 504, 529}                  # may pass by themselves (529: Anthropic, overloaded)

# A GET: asking twice does no harm.
# A POST without a key: repeat only 429 or 503 from the service itself, ConnectError and ConnectTimeout (section 7).
def ask(path, tries=5):
    for i in range(tries):
        try:
            r = client.get(path)
            if r.status_code not in LATER:
                return r
            why, wait = r.status_code, r.headers.get("retry-after")
        except httpx.TransportError as e:               # no whole answer: refused, reset, timeout
            why, wait = type(e).__name__, None
        if wait and wait.isdigit():                     # the server says when: that long, and a little by chance
            wait = int(wait) + random.uniform(0, 1)
        else:                                           # up to 1, 2, 4, 8 s
            wait = random.uniform(0, min(2 ** i, 30))
        if i == tries - 1 or wait > 60:                 # too often, or too long to wait here
            break
        print(f"try {i + 1}: {why}, again in {wait:.1f} s")
        time.sleep(wait)
    raise RuntimeError(f"gave up after {i + 1} tries: {why}")

r = ask("/v1/chats/1")
print(r.status_code, r.text)
