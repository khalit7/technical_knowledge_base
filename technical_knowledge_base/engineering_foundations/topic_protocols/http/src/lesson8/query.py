import httpx

r = httpx.get("http://chat.test/v1/chats", params={"title": "sun & sky", "pinned": "true"})
print(r.request.url.raw_path.decode())
print(r.json())
