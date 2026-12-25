"""keyed.py with one thing more: some calls wait for a person. The page prints the part between the two marks."""
import json, pathlib
from keyed import STATE, open_calls, save

# shown
ASK_FIRST = {"send_message"}         # tools that need a yes

def asked(name, args, key):
    """The result of the call, or None while there is no answer."""
    question = pathlib.Path(f"{key}.question")
    answer = pathlib.Path(f"{key}.answer")
    if not question.exists():
        question.write_text(fingerprint())   # the files now
    if not answer.exists():
        return None
    if answer.read_text().strip() != "yes":
        return ("Not done. The person says: "
                + answer.read_text().strip())
    if question.read_text() != fingerprint():
        return ("Unclear: the files have changed since the "
                "question was asked, perhaps by this very call "
                "before a stop. Look at them first.")
    return act(name, args, key)

def work(task):
    if STATE.exists():
        messages = json.loads(STATE.read_text())
    else:
        messages = first_messages(task)
    while True:
        calls = open_calls(messages)
        if calls:
            name, args = calls[0]
            key = f"{STATE.stem}-{len(messages)}"
            do = asked if name in ASK_FIRST else act
            result = do(name, args, key)
            if result is None:
                return f"May I? {name}: {args}"   # the end
            messages.append({"role": "tool", "content": result})
        elif messages[-1]["role"] == "assistant":
            return messages[-1]["content"]
        else:
            messages.append({"role": "assistant", "content": ask_model(messages)})
        save(messages)
# end
