from loop import ask

for message in ask("What was the 2010 population of the town "
                   "where Bennett Hill Farm is located?"):
    text = " ".join((message.get("content") or "").split())
    if text:
        print(message["role"], "|", text[:110])
    for call in message.get("tool_calls", []):
        print("assistant | CALL", call["function"]["arguments"])
