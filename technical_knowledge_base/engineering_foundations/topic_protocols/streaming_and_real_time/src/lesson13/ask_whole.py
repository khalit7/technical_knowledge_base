import httpx, json

url = "http://chat.test/v1/messages"
body = {"question": "Tell me about the sky.", "stream": True}
answer = httpx.post(url, json=body)     # comes back when all is there
for event in answer.text.split("\n\n"):
    if "event: piece" in event:
        word = json.loads(event.split("data: ")[1])["text"]
        print(word, end="", flush=True)
