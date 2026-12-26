import httpx, time

client = httpx.Client(base_url="http://chat.test")
address = client.post("/v1/jobs", json={"question": "What colour is the sky?"}).headers["location"]
job = client.get(address).json()
while job["status"] == "working":
    time.sleep(1)
    job = client.get(address).json()
print(job["answer"])
