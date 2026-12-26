import httpx

client = httpx.Client(base_url="http://chat.test")
ask, chats = {"limit": 3}, []
while True:
    page = client.get("/v1/chats", params=ask).json()
    chats += page["chats"]
    if page["next"] is None:          # no mark: that was the last page
        break
    ask["after"] = page["next"]       # hand the mark back as it came
print([c["id"] for c in chats])
