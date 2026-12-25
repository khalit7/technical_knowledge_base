def work(task):
    messages = [STANDING_TEXT, task]
    while True:
        reply = model(messages)            # the model reads everything so far, and writes
        messages.append(reply)
        calls = find_calls(reply)          # are there tool calls in the text?
        if not calls:
            return reply                   # none: finished
        for name, arguments in calls:
            result = TOOLS[name](**arguments)  # the program does it
            messages.append(result)            # the model will see this next time
