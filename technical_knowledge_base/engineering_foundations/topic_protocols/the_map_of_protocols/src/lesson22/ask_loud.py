import httpx, sys

token = open("token.txt").read()
limit = httpx.Timeout(90, connect=5)      # 5 s for the connection, 90 s of silence
try:
    r = httpx.post("https://chat.test/v1/messages", timeout=limit,
                   headers={"Authorization": f"Bearer {token}"},
                   json={"question": sys.argv[1]})
    r.raise_for_status()
    print(r.json()["answer"])
except httpx.HTTPStatusError as e:
    print(e.response.status_code, e.response.headers.get("request-id"), e.response.text[:110])
except httpx.HTTPError as e:
    print(type(e).__name__, e)
