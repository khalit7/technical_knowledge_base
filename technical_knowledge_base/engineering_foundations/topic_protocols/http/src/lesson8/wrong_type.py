import httpx

URL, question = "http://chat.test/v1/messages", {"question": "What colour is the sky?"}

for how in ("json", "data"):
    r = httpx.post(URL, **{how: question})       # json=question, then data=question
    print(how, "|", r.request.headers["content-type"], "|", r.request.content.decode())
    print("    ->", r.status_code, r.text)
