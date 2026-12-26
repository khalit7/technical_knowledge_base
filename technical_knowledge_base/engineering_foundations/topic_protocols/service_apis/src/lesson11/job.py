import httpx, time

client = httpx.Client(base_url="http://chat.test")
start = time.time()
question = {"question": "What colour is the sky?"}
r = client.post("/v1/jobs", json=question)
address = r.headers["location"]       # where to ask
print(f"{time.time() - start:5.1f} s: {r.status_code} {r.text}")
print("         ask at", address)
while True:
    r = client.get(address)
    job = r.json()
    print(f"{time.time() - start:5.1f} s: {r.status_code} {r.text}")
    if job["status"] in ("done", "failed", "cancelled"):
        break
    time.sleep(int(r.headers.get("retry-after", 5)))  # the service says when
