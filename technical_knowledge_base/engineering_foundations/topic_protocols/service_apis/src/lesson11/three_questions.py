import httpx, random, time

client = httpx.Client(base_url="http://chat.test")
start = time.time()
three = ["What colour is the sky?", "Why is snow white?", "Who paints it?"]
for question in three:
    while True:
        r = client.post("/v1/messages", json={"question": question})
        print(f"{time.time() - start:5.1f} s:", r.status_code, r.headers["ratelimit"])
        if r.status_code != 429:
            break
        if r.json()["error"]["type"] != "too_many_requests":
            raise SystemExit("waiting will not help: " + r.text)
        time.sleep(int(r.headers["retry-after"]) + random.uniform(0, 5))
