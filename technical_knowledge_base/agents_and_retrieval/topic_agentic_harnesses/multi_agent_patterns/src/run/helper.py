def work(task, tools):
    messages = [STANDING_TEXT, task]  # a new list: an empty window
    while True:
        reply = model(messages, tools)
        messages.append(reply)
        calls = find_calls(reply)
        if not calls:
            return reply            # only this text goes out
        for name, arguments in calls:
            messages.append(tools[name](**arguments))

def ask_helper(question):
    return work(question, LOOK)     # the same loop once more

LOOK = {"read_file": read_file, "run_command": run_command}
ALL = {**LOOK, "edit_file": edit_file, "ask_helper": ask_helper}
answer = work(TASK, ALL)
