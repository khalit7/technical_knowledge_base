import httpx

r = httpx.get("http://chat.test/v1/chat/1")      # a typing mistake: chat, not chats
print(r.status_code, r.json())                   # no exception so far
try:
    r.raise_for_status()                         # raises for everything but 2xx
except httpx.HTTPStatusError as e:
    print(type(e).__name__, "|", str(e).splitlines()[0])
