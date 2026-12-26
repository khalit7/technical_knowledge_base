import sys
from finch import SYSTEM, TOOLS, Settings, act, ask_model, find_calls

s = Settings()
tools = [TOOLS[name] for name in s.tools]
messages = [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": sys.argv[2]}]
for turn in range(31):              # the limit
    reply = ask_model(messages, s, tools)
    messages.append({"role": "assistant", "content": reply["text"]})
    calls = find_calls(reply["text"])
    if not calls:                   # no call: this is the end
        print(reply["text"])
        break
    for name, args in calls:        # carry it out, in the sandbox
        done = act(name, args, sys.argv[1], s)
        messages.append({"role": "tool",
                         "content": done["result"]})
