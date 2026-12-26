import httpx, time

client = httpx.Client(base_url="http://chat.test")

def change(path, edit):
    while True:
        r = client.get(path)                             # 1. read the chat and its ETag
        etag, chat = r.headers["etag"], r.json()
        edit(chat)                                       # 2. change my own copy
        r = client.put(path, json=chat, headers={"If-Match": etag})
        if r.status_code != 412:                         # 3. done, or an error that repeating does not cure
            r.raise_for_status()
            return r.json()
        print("412: somebody was faster, I read again")

def pin(chat):
    time.sleep(1)                                        # Ben thinks for a second; Ana saves in this time
    chat["pinned"] = True

print(change("/v1/chats/2", pin))
