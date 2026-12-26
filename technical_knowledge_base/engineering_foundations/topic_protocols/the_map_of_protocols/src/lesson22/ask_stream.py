import httpx, json, sys

token = open("token.txt").read()
limit = httpx.Timeout(90, connect=5)      # 5 s for the connection, 90 s of silence
with httpx.stream("POST", "https://chat.test/v1/messages", timeout=limit,
                  headers={"Authorization": f"Bearer {token}"},
                  json={"question": sys.argv[1], "stream": True}) as r:
    r.raise_for_status()
    done = False
    for line in r.iter_lines():
        if line == "event: done":
            done = True
        elif line.startswith('data: {"text"'):
            print(json.loads(line[6:])["text"], end="", flush=True)
print("" if done else " [cut off]")
