import json, os, pathlib

STATE = pathlib.Path("closing-time.json")           # one file for each run

def save(messages):
    new = STATE.with_suffix(".new")
    new.write_text(json.dumps(messages))
    os.replace(new, STATE)                          # the old file or the new one, never half of one

def work(task):
    if STATE.exists():
        messages = json.loads(STATE.read_text())
    else:
        messages = first_messages(task)
    if messages[-1]["role"] == "assistant":         # the run was finished already
        return messages[-1]["content"]
    while True:
        reply = ask_model(messages)
        messages.append({"role": "assistant", "content": reply})
        calls = find_calls(reply)
        for name, args in calls:
            messages.append({"role": "tool", "content": act(name, args)})
        save(messages)                              # this step is done: write it down
        if not calls:
            return reply
