import json, os, pathlib

STATE = pathlib.Path("closing-time.json")

def save(messages):                                 # as before
    new = STATE.with_suffix(".new")
    new.write_text(json.dumps(messages))
    os.replace(new, STATE)

def open_calls(messages):
    """The calls of the last reply that have no result yet."""
    results = 0
    for m in reversed(messages):
        if m["role"] == "assistant":
            return find_calls(m["content"])[results:]
        results += 1
    return []

def work(task):
    if STATE.exists():
        messages = json.loads(STATE.read_text())
    else:
        messages = first_messages(task)
    while True:                                     # each round: one thing, then save
        calls = open_calls(messages)
        if calls:
            name, args = calls[0]
            key = f"{STATE.stem}-{len(messages)}"   # the same after a restart
            messages.append({"role": "tool", "content": act(name, args, key)})
        elif messages[-1]["role"] == "assistant":   # a reply without a call: finished
            return messages[-1]["content"]
        else:
            messages.append({"role": "assistant", "content": ask_model(messages)})
        save(messages)
