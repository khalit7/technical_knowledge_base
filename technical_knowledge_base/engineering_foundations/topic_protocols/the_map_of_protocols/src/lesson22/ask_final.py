import httpx, json, sys

token = open("token.txt").read()
limit = httpx.Timeout(90, connect=5)      # 5 s for the connection, 90 s of silence
try:
    with httpx.stream("POST", "https://chat.test/v1/messages", timeout=limit,
                      headers={"Authorization": f"Bearer {token}"},
                      json={"question": sys.argv[1], "stream": True}) as r:
        if r.is_error:
            r.read()                      # fetch the text of the error, too
        r.raise_for_status()
        done = False
        for line in r.iter_lines():
            if line == "event: done":
                done = True
            elif line.startswith('data: {"text"'):
                print(json.loads(line[6:])["text"], end="", flush=True)
    print("" if done else " [cut off]")
except httpx.HTTPStatusError as e:
    print(e.response.status_code, e.response.headers.get("request-id"), e.response.text[:110])
except httpx.HTTPError as e:
    print("\n" + type(e).__name__, e)
