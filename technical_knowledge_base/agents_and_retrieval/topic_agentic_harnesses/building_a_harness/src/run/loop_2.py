import json, time, urllib.error
from finch import SYSTEM, TOOLS, act, ask_model, find_calls, tool
from sandbox import run                        # starts a command in the closed box

HANDS = [TOOLS[t] for t in ("read_file", "edit_file", "run_command")]
FINISH = tool("finish", "End the work on this task. Call it only when "
              "the task is done.", report="One or two sentences on what "
              "you did")
START = SYSTEM.replace("answer in one or two sentences, without a "
                       "tool call", "call finish")
SILENT = ("Your reply holds no tool call. If the task is done, "
          "call finish. If not, go on.")
WINDOW = 32_768                                # tokens

AGAIN = ("Not carried out: you made exactly this call before, and "
         "nothing in the project has changed since. The result is the "
         "same, it stands above. Do something else, or finish.")

def files(project):                            # every file and what is in it
    return {str(p): p.read_bytes() for p in project.rglob("*")
            if p.is_file() and not p.is_symlink()}

def work(task, project, settings, most_calls=30, most_tokens=500_000,
         most_seconds=600, test=None):
    messages = [{"role": "system", "content": START},
                {"role": "user", "content": task}]
    made = tokens = silent = circles = 0
    seen, before, start = set(), files(project), time.time()
    try:
        while True:
            if tokens > most_tokens:
                return "program: too many tokens"
            if time.time() - start > most_seconds:
                return "program: out of time"

            try:
                answer = ask_model(messages, settings, HANDS + [FINISH])
            except urllib.error.HTTPError as err:
                if b"context length" in err.read():
                    return "program: no room left"
                raise                          # any other error
            used = answer["tokens_in"] + answer["tokens_out"]
            tokens += used
            if used >= WINDOW:
                return "program: no room left"
            if answer["finish"] == "length":
                return "program: the reply was cut off"

            messages.append({"role": "assistant", "content": answer["text"]})
            calls = find_calls(answer["text"])
            if not calls:
                if silent == 3:
                    return "program: four replies without a call"
                silent += 1
                messages.append({"role": "user", "content": SILENT})
            for name, args in calls:
                silent = 0
                if name == "finish":
                    report = args.get("report", "")
                    return f"model: says it is finished: {report}"

                if made == most_calls:
                    return "program: too many calls"
                made += 1

                call = name + json.dumps(args)
                if call in seen:
                    result, circles = AGAIN, circles + 1
                    if circles == 5:
                        return "program: going round in circles"
                else:
                    result = act(name, args, project, settings)["result"]
                    circles = 0
                    seen.add(call)
                    if files(project) != before:
                        seen, before = set(), files(project)
                messages.append({"role": "tool", "content": result})

                if test and run(test, project)["code"] == 0:
                    return "world: the test passes"

    except KeyboardInterrupt:
        return "person: stopped by hand"
