"""The printed program against a stub server, case by case (no model). usage: python3 -B run/test_one_call.py <folder of the kiosk project>   Exit 1 on a problem."""
import contextlib, io, json, os, pathlib, shutil, sys, tempfile, urllib.request
here = pathlib.Path(__file__).resolve().parent; code = (here / "one_call.py").read_text()
call = lambda p, n="read_file", a="path": f"<tool_call>\n<function={n}>\n<parameter={a}>\n{p}\n</parameter>\n</function>\n</tool_call>"
M, R, X = call("kiosk/money.py"), call("README.md"), "\n<tool_response>\nINVENTED\n</tool_response>\n"; bad = 0
def run(first, finish="stop"):
    """the messages sent the second time (None: the program did not ask again) and what was printed"""
    sent = []
    def server(request):
        sent.append(json.loads(request.data)["messages"]); t, f = (first, finish) if len(sent) == 1 else ("DONE", "stop")
        return io.StringIO(json.dumps({"choices": [{"message": {"content": t}, "finish_reason": f}]}))
    real, out, end = urllib.request.urlopen, io.StringIO(), ""; urllib.request.urlopen = server
    try:
        with contextlib.redirect_stdout(out): exec(compile(code, "one_call.py", "exec"), {"__name__": "x"})
    except SystemExit as e: end = str(e)
    finally: urllib.request.urlopen = real
    return (sent[1][1:] if len(sent) > 1 else None), out.getvalue(), end
def case(name, first, results, kept=None, finish="stop", stops=""):
    """results: how each tool message must begin, in order; kept: the reply in the list"""
    global bad; m, out, end = run(first, finish); got = None if m is None else [x["content"][:len(w)] for x, w in zip(m[1:], results or [])]
    ok = (m is None) if results is None else m is not None and len(m) == len(results) + 1 and got == results and m[0]["content"] == (first if kept is None else kept)
    ok = ok and stops in end and bool(end) == bool(stops); bad += not ok; print("ok " if ok else "BAD", name, "" if ok else (m, end))
with tempfile.TemporaryDirectory() as t:
    for x in ("kiosk", "README.md", "RULES.md"): s = pathlib.Path(sys.argv[1]).resolve() / x; (shutil.copytree if s.is_dir() else shutil.copy)(s, pathlib.Path(t) / x)
    shutil.copy(here / "tools.json", t); os.chdir(t); A, B, D, N = '"""Amounts of money', "# kiosk", "Error: a call could not be read", "Error: read_file needs exactly"
    case("one call", M, [A]); case("words before the call", "Let me look.\n" + M, [A]); case("two calls", M + "\n" + R, [A, B]); case("two calls, no line break", M + R, [A, B])
    case("invented result between two calls", M + X + R, [A], M); case("invented result after a call", M + X, [A], M); case("words after a call", M + "\nI will wait.", [A], M)
    case("no <tool_call>", M.replace("<tool_call>\n", ""), [D]); case("no <function=", M.replace("<function=read_file>\n", ""), [D]); case("no </function>", M.replace("</function>\n", ""), [D]); case("no </tool_call>", M.replace("\n</tool_call>", ""), [D])
    case("no <parameter=", M.replace("<parameter=path>\n", ""), [N]); case("no </parameter>", M.replace("</parameter>\n", ""), [N])
    case("second call damaged", M + "\n" + R.replace("</function>\n", ""), [A, D]); case("first damaged, second whole", M.replace("</function>\n", "") + "\n" + R, [D]); case("empty marks", "<tool_call>\n</tool_call>", [D])
    case("unknown tool", call("kiosk", "list_directory"), ["Error: there is no tool 'list_directory'"]); case("wrong argument", call("kiosk/money.py", a="file"), [N]); case("no such file", call("kiosk/tills.py"), ["Error: there is no file"]); case("a path outside", call("../../etc/hostname"), ["Error: there is no file"])
    case("cut reply", M[:60], None, finish="length", stops="cut off"); case("no call", "The line is wrong.", None); os.chdir("/")
print("problems", bad); sys.exit(bool(bad))
