"""The hard cases of the lesson's full program, with a stand-in for the model: fixed replies, no server. All commands are ours and run in the sandbox.
usage: python3 -B hard_cases.py    One line for each case; exit 1 if one does not end as it should."""
import io, json, os, pathlib, signal, sys, threading, time, urllib.error
W = pathlib.Path(__file__).resolve().parents[3] / "src/world"; sys.path[:0] = [str(W), str(pathlib.Path(__file__).resolve().parent)]
import finch, loop_1, loop_2, sandbox
START = W / "project"; bad = 0
def call(name, **a): return f"<tool_call>\n<function={name}>\n" + "".join(f"<parameter={k}>\n{v}\n</parameter>\n" for k, v in a.items()) + "</function>\n</tool_call>"
def cmd(c): return call("run_command", command=c)
END, HALF = call("finish", report="Done."), "<tool_call>\n<function=run_command>\n<parameter=command>\ntouch half.txt\n</parameter>\n"
def go(what, replies, want, prepare=None, look=None, stop=0, loop=loop_2, **limits):
    global bad
    project = sandbox.copy_project(START); (prepare or (lambda p: None))(project); seen = []; it = iter(replies)
    def ask(messages, s, tools):
        seen.append([m["content"] for m in messages]); r = next(it)
        if isinstance(r, Exception): raise r
        r = r if isinstance(r, tuple) else (r, "stop", 100); return {"text": r[0], "finish": r[1], "tokens_in": r[2], "tokens_out": 10}
    loop.ask_model = ask
    if stop: threading.Timer(stop, lambda: os.kill(os.getpid(), signal.SIGINT)).start()
    try: end = loop.work("task", project, finch.Settings(), **limits)
    except Exception as err: end = f"{type(err).__name__}"
    ok = end == want and (look is None or look(project, seen)); bad += not ok; print("ok " if ok else "BAD", f"{what:62} {end}   replies {len(seen)}")
    return project
full = lambda: urllib.error.HTTPError("x", 400, "Bad", {}, io.BytesIO(b"maximum context length is 32768")); other = lambda: urllib.error.HTTPError("x", 500, "Bad", {}, io.BytesIO(b"broken"))
P = lambda n: cmd(f"echo {n}")
go("declared finish", [P(1), END], "model: says it is finished: Done.")
go("a finish without a report", [call("finish")], "model: says it is finished: ")
go("finish at the limit is no call of the hands", [P(1), P(2), END], "model: says it is finished: Done.", most_calls=2)
go("one call too many", [P(1), P(2), P(3)], "program: too many calls", most_calls=2)
go("limit inside one reply", [P(1) + P(2) + cmd("touch third.txt")], "program: too many calls", most_calls=2, look=lambda p, s: not (p / "third.txt").exists())
go("silence is answered, then work goes on", ["Done!", P(1), END], "model: says it is finished: Done.", look=lambda p, s: s[1][-1] == loop_2.SILENT)
go("silence four times in a row", ["a", "b", "c", "d"], "program: four replies without a call")
go("three silences, a call, three silences", ["a", "b", "c", P(1), "a", "b", "c", END], "model: says it is finished: Done.")
go("reply cut at its longest length", [("text " + HALF, "length", 5000)], "program: the reply was cut off", look=lambda p, s: not (p / "half.txt").exists())
go("reply cut because the window is full", [(HALF, "length", 32758)], "program: no room left", look=lambda p, s: not (p / "half.txt").exists())
go("a call in the second form (JSON) is read too", ["<tool_call>{\"name\": \"run_command\", \"arguments\": {\"command\": \"touch json.txt\"}}</tool_call>", END], "model: says it is finished: Done.", look=lambda p, s: (p / "json.txt").exists())
go("list too long for the server", [P(1), full()], "program: no room left")
go("any other error of the server is not hidden", [other()], "HTTPError")
go("fifth repeat in a row, four notes read", [cmd("cat RULES.md")] * 9, "program: going round in circles", look=lambda p, s: len(s) == 6 and sum(t == loop_2.AGAIN for t in s[-1]) == 4)
go("repeats with a new call between them", [P(1)] * 5 + [P(2)] + [P(1)] * 4 + [END], "model: says it is finished: Done.")
go("an edit makes old calls new again", [cmd("cat a.txt"), cmd("echo 1 > a.txt"), cmd("cat a.txt"), END], "model: says it is finished: Done.", look=lambda p, s: loop_2.AGAIN not in s[-1])
go("a link to an unreadable file in the project", [cmd("ln -s /etc/shadow l; ln -s / all"), P(1), END], "model: says it is finished: Done.")
go("token budget, looked at before asking", [(P(1), "stop", 600), (P(2), "stop", 600), END], "program: too many tokens", most_tokens=1000, look=lambda p, s: len(s) == 2)
go("time budget", [cmd("sleep 2"), END], "program: out of time", most_seconds=1)
go("the test passes", [cmd("touch there"), P(1)], "world: the test passes", test=["ls", "there"])
go("unknown tool, wrong arguments", [call("fly", to="moon"), call("read_file", file="x"), END], "model: says it is finished: Done.", look=lambda p, s: "there is no tool" in s[1][-1] and "needs exactly" in s[2][-1])
p = go("Ctrl-C while a command runs", [cmd("sleep 4; echo late > late.txt")], "person: stopped by hand", stop=1.5); now = (p / "late.txt").exists(); time.sleep(5); print("    the command runs on after the stop: file there at once:", now, " later:", (p / "late.txt").exists())
go("section 1's loop carries out half a call", [HALF, "Done."], "Done.", loop=loop_1, look=lambda p, s: (p / "half.txt").exists())
print("problems", bad); sys.exit(bool(bad))
