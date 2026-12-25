# lesson 1's functions, for three tools
from finch import SYSTEM, TOOLS, act, ask_model, find_calls

HANDS = [TOOLS[t] for t in ("read_file", "edit_file", "run_command")]

def work(task, project, settings):
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": task}]
    while True:                                # one lap
        reply = ask_model(messages, settings, HANDS)["text"]
        messages.append({"role": "assistant", "content": reply})
        calls = find_calls(reply)              # none, one, several
        if not calls:
            return reply                       # the only way out
        for name, args in calls:
            result = act(name, args, project, settings)["result"]
            messages.append({"role": "tool", "content": result})
