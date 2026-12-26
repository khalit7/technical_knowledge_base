import httpx

with httpx.Client(base_url="http://chat.test") as client:
    r = client.post("/v1/messages", json={"question": "What colour is the sky?"})
    print(r.status_code, r.headers["content-type"])
    print(r.json()["answer"])

    print("\nwhat httpx sent:")
    print(r.request.method, r.request.url.raw_path.decode())
    for name, value in r.request.headers.items():
        print(f"{name}: {value}")
    print(r.request.content.decode())
