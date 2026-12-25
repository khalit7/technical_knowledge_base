"""The loop as printed in lesson 0, run on the recorded replies of the tiny task: the record stands in for the model, the tools run in the world's sandbox.
usage: python3 -B src/lesson0/loop.py    Prints the messages and whether they are the recorded ones."""
import json, pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent; W = HERE.parent / "world"; sys.path.insert(0, str(W))
import finch, sandbox
tiny = json.load(open(W / "out/tiny.json")); recorded = [r["text"] for r in tiny["replies"]]
project = sandbox.copy_project(pathlib.Path.home() / "kb_data/agents/world/tasks/five-cents/start")
STANDING_TEXT = tiny["system"]["text"]
model = lambda messages: recorded[(len(messages) - 2) // 2]
find_calls = finch.find_calls
TOOLS = {name: (lambda name: lambda **arguments: finch.act(name, arguments, project, finch.Settings())["result"])(name) for name in finch.Settings().tools}
seen = []
# shown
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
# end
if __name__ == "__main__":
    keep = model
    def model(messages): seen[:] = messages; return keep(messages)
    last = work(tiny["task"]["text"]); got = seen + [last]
    shutil.rmtree(project.parent)
    want = [tiny["system"]["text"], tiny["task"]["text"]] + [x for r in tiny["replies"] for x in [r["text"]] + [c["result"] for c in r["calls"]]]
    for i, m in enumerate(got, 1): print(i, m[:70].replace("\n", " "))
    ok = got == want; print("the same", len(want), "messages as recorded:", ok); json.dump({"messages": len(got), "same as recorded": ok}, open(HERE / "out/loop.json", "w")); sys.exit(not ok)
