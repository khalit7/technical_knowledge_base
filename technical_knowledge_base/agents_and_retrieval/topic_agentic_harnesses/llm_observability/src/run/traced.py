import json, time, uuid
from contextlib import contextmanager

run_id = uuid.uuid4().hex[:8]                 # another one at every start of the program
open_spans, count = [], 0                     # open_spans: those we are inside of, outermost first

@contextmanager
def span(name, **facts):
    global count
    count += 1
    s = {"run": run_id, "id": count, "parent": open_spans[-1]["id"] if open_spans else None,
         "name": name, "start": time.time(), **facts}
    open_spans.append(s)
    try:
        yield s                               # the work happens here; it may add facts
    except Exception as err:
        s["error"] = repr(err)                # the work failed: note it, and let the error go on
        raise
    finally:
        open_spans.pop()
        s["end"] = time.time()
        with open("trace.jsonl", "a") as f:
            f.write(json.dumps(s) + "\n")     # one line for each span, written when it ends


def work(task):                               # finch's loop, with three kinds of span
    messages = first_messages(task)
    with span("invoke_agent finch", task=task) as run:
        while True:
            with span("chat small") as s:
                reply = ask_model(messages)   # the text, and how much was read and written
                s.update(reply)
            messages.append({"role": "assistant", "content": reply["text"]})
            calls = find_calls(reply["text"])
            if not calls:
                run["last"] = reply["text"]
                return reply["text"]
            for name, args in calls:
                with span("execute_tool " + name, args=args) as s:
                    s["result"] = act(name, args)
                messages.append({"role": "tool", "content": s["result"]})
