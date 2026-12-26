import httpx, json

url = "http://chat.test/v1/messages"
body = {"question": "Tell me about the sky.", "stream": True}
with httpx.stream("POST", url, json=body) as answer:
    for new in answer.iter_text():
        for line in new.split("\n"):
            if line.startswith("data: "):
                word = json.loads(line[6:]).get("text", "")
                print(word, end="", flush=True)
