import httpx, json
from sse import fields

url = "http://chat.test/v1/messages"
body = {"question": "Tell me about the sky.", "stream": True}
rest, finished = "", False
try:
    with httpx.stream("POST", url, json=body) as answer:
        answer.raise_for_status()
        for new in answer.iter_text():
            rest = (rest + new).replace("\r\n", "\n")
            while "\n\n" in rest:
                event, rest = rest.split("\n\n", 1)
                field = fields(event)
                kind = field.get("event")
                if kind not in ("piece", "error", "done"):
                    continue                 # not known: pass over it
                data = json.loads(field["data"])
                if kind == "piece":
                    print(data["text"], end="", flush=True)
                if kind == "error":
                    print("\nthe service says:", data["message"])
                if kind == "done":
                    finished = True          # only this proves it
except httpx.TransportError as error:        # cut, or silent too long
    print("\nthe connection says:", error)
print("\nfinished:", finished)
