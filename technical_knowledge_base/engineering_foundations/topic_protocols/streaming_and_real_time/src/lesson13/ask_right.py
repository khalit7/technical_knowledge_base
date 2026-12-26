import httpx, json
from sse import fields

url = "http://chat.test/v1/messages"
body = {"question": "Tell me about the sky.", "stream": True}
rest = ""
with httpx.stream("POST", url, json=body) as answer:
    for new in answer.iter_text():
        rest = (rest + new).replace("\r\n", "\n")   # keep it
        while "\n\n" in rest:                # one event is complete
            event, rest = rest.split("\n\n", 1)
            field = fields(event)
            if field.get("event") == "piece":
                word = json.loads(field["data"])["text"]
                print(word, end="", flush=True)
