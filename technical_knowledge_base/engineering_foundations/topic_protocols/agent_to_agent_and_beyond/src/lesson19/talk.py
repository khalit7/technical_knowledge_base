import httpx, json, sys, time, uuid

http = httpx.Client(base_url=sys.argv[1], headers={"A2A-Version": "1.0"}, timeout=30)
card = http.get("/.well-known/agent-card.json").json()
address = card["supportedInterfaces"][0]["url"]
start = time.time()

def events(method, params):                     # one request, many events back
    request = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    with http.stream("POST", address, json=request) as answer:
        if "event-stream" not in answer.headers["content-type"]:
            raise SystemExit(answer.read().decode())        # an error: no events
        for line in answer.iter_lines():
            if line.startswith("data: "):
                yield json.loads(line[6:])["result"]

def ask(method, params):                        # one request, one answer
    request = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    return http.post(address, json=request).json()

def message(text, belongs={}):                  # belongs: the number that this message carries
    m = {"messageId": str(uuid.uuid4()), "role": "ROLE_USER", "parts": [{"text": text}]}
    return {"message": {**m, **belongs}}

def note(kind, state="", words=""):
    print(f"{(time.time() - start) * 1000:5.0f} ms  {kind:<15} {state:<15} {words}".rstrip())

def show(event):
    (kind, what), = event.items()               # task, statusUpdate, artifactUpdate or message
    status = what.get("status", {})
    pieces = [status.get("message"), what.get("artifact"), *what.get("artifacts", []), what]
    words = " / ".join(p["text"].strip() for piece in pieces if piece for p in piece.get("parts", []))
    note(kind, status.get("state", "").removeprefix("TASK_STATE_"), words)

def say(text, belongs):
    note("you say:", "", text)
    for event in events("SendStreamingMessage", message(text, belongs)):
        show(event)
        if "task" in event:
            belongs = {"taskId": event["task"]["id"]}               # the painter gives the number
        if "message" in event:                  # an answer without a task: only the conversation has a number
            belongs = {"contextId": event["message"]["contextId"]}
    return belongs

if __name__ == "__main__":
    belongs = {}
    for text in sys.argv[2:]:                   # all texts belong to one task
        belongs = say(text, belongs)
