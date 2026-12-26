"""Asks as the LLM libraries do (their rule, written down here; the libraries themselves are not in the image): up to 2 repeats after a 5xx, waits of 0.5 and 1 s, each times 0.75 to 1. usage: as_library.py <seconds of silence allowed>"""
import httpx, random, sys, time
t = time.perf_counter(); c = httpx.Client(timeout=httpx.Timeout(float(sys.argv[1]), connect=5))
for i in range(3):
    try: r = c.post('http://chat.test/v1/messages', json={'question': 'Why is the sky blue?'}); why = r.status_code
    except httpx.TransportError as e: why = type(e).__name__
    print(f'try {i + 1}: {why} at {time.perf_counter() - t:.1f} s', flush=True)
    if why == 200: break
    if i < 2: time.sleep(.5 * 2 ** i * random.uniform(.75, 1))
