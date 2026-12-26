"""What the libraries do, without a model: a script answers in its place. Writes ../runs17/probes.json (and first requests to ../runs17/first.json).
usage: python3 -B probes.py [name ...]"""
import json, pathlib, shutil, sqlite3, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent; WORLD = HERE.parents[2] / "src/world"; sys.path[:0] = [str(HERE), str(WORLD)]
import finch, libs, sandbox as S
from proxy import Proxy, scripted
from tools17 import SYSTEM_REPORT, make_tools
from libs import Report, run as one_loop
from pydantic_ai import Agent, NativeOutput, PromptedOutput, Tool, ToolOutput
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.providers.vllm import VLLMProvider
import agents as oa
P = Proxy(); OUT = HERE.parent / "runs17"; TINY = json.loads((WORLD / "out/tiny.json").read_text()); s = finch.Settings(model="small"); n = [0]
def address(replies): n[0] += 1; return P.new(f"p{n[0]}", scripted(replies))
def pmodel(c, provider=VLLMProvider): return OpenAIChatModel("Qwen/Qwen3.5-4B", provider=provider(openai_client=c))
def omodel(c): return oa.OpenAIChatCompletionsModel(model="small", openai_client=c)
QUIET = oa.RunConfig(tracing_disabled=True)
def tail(log, k=1): return [m for m in log[-1]["request"]["messages"][-k:]]
def attempt(f):
    try: r = f(); return {"ended": "answer", "value": str(getattr(r, "output", getattr(r, "final_output", r)))[:400]}
    except Exception as e: return {"ended": type(e).__name__, "value": str(e)[:400]}
def prun(a, tools, text="Go.", **k): u = k.pop("usage_limits", None); return attempt(lambda: one_loop(a, lambda c: Agent(pmodel(c), tools=tools, **k).run(text, usage_limits=u)))
def orun(a, tools, text="Go.", config=QUIET, **k): return attempt(lambda: one_loop(a, lambda c: oa.Runner.run(oa.Agent(name="finch", model=omodel(c), tools=[oa.function_tool(f) for f in tools], **k), text, run_config=config)))

def read_file(path: str, first_line: int = 1) -> str:
    """Read a text file.

    Args:
        path: Path of the file
        first_line: The line to begin with
    """
    ran.append([path, first_line]); return "text"
ran = []


def tiny():
    """The tiny task of the course with the recorded replies, in each library: is the file repaired?"""
    calls = [[(c["name"], c["args"]) for c in r["calls"]] for r in TINY["replies"]]; out, first = {}, {}; last = TINY["replies"][-1]["text"]
    code = lambda c: "<code>\n" + "\n".join(f"print({n}(**{a!r}))" for n, a in c) + "\n</code>"
    fin = {"file": "kiosk/money.py", "cause": "The cents were printed without a leading zero.", "solved": True}
    for name in ("pai", "oai", "smol", "rep_tool", "rep_native", "rep_prompt"):
        def reply(k, body, name=name):
            if k < 3: return {"text": code(calls[k])} if name == "smol" else {"calls": calls[k]}
            return {"text": "<code>\nfinal_answer('Repaired.')\n</code>"} if name == "smol" else {"calls": [("final_result", fin)]} if name == "rep_tool" else {"text": json.dumps(fin) if name.startswith("rep") else last}
        a, log = address(reply); project = S.copy_project(WORLD / "project", tempfile.mkdtemp(prefix="finch_")); f = project / "kiosk/money.py"; f.write_text(f.read_text().replace("{rest:02}", "{rest}").replace("{rest:02d}", "{rest}")); before = f.read_text()
        end = libs.SETUPS[name](TINY["task"]["text"], project, a, s, lambda *x: None); out[name] = {**end, "requests": len(log), "file changed": f.read_text() != before, "line": [l for l in f.read_text().split("\n") if "{rest" in l], "last results": [str(m.get("content"))[:200] for m in log[-1]["request"]["messages"] if m["role"] == "tool"][:3]}
        first[name] = log[0]["request"]; shutil.rmtree(project.parent)
    first["plain"] = {"messages": [{"role": "system", "content": finch.SYSTEM}, {"role": "user", "content": TINY["task"]["text"]}], "tools": [finch.TOOLS[t] for t in s.tools]}
    for route, kind in (("rep_native", NativeOutput), ("rep_prompt", PromptedOutput)):      # the same with the provider for OpenAI's own server
        a, log = address(lambda k, b: {"text": json.dumps(fin)}); attempt(lambda: one_loop(a, lambda c: Agent(pmodel(c, OpenAIProvider), instructions=SYSTEM_REPORT, tools=make_tools(None, s), output_type=kind(Report)).run(TINY["task"]["text"]))); first[route + ", OpenAIProvider"] = log[0]["request"]
    (OUT / "first.json").write_text(json.dumps(first, indent=1)); return out


def arguments():
    """Arguments of the wrong kind: does the function run, and what does the model get to read?"""
    out = {}
    for what, args in (("first_line is a word", {"path": "a.txt", "first_line": "ten"}), ("first_line is the text 10", {"path": "a.txt", "first_line": "10"}), ("path is missing", {"first_line": 3}), ("an argument that does not exist", {"path": "a.txt", "lines": 5}), ("no JSON", '{"path": "a.txt"')):
        for lib, run in (("pai", prun), ("oai", orun)):
            ran.clear(); a, log = address(lambda k, b: {"calls": [("read_file", args)]} if k == 0 else {"text": "done"}); end = run(a, [read_file]); out[f"{lib}: {what}"] = {**end, "function ran with": list(ran), "back to the model": tail(log)[0].get("content") if len(log) > 1 else None}
    return out


def names():
    """A tool that does not exist, asked for once and twice."""
    out = {}
    for times in (1, 2):
        rep = lambda k, b: {"calls": [("list_directory", {"path": "."})]} if k < times else {"text": "done"}
        for lib, run, k in (("pai", prun, {}), ("pai, 5 retries", prun, {"retries": {"tools": 5}}), ("oai", orun, {}), ("oai, return_error_to_model", orun, {"config": oa.RunConfig(tracing_disabled=True, tool_not_found_behavior="return_error_to_model")})):
            a, log = address(rep); end = run(a, [read_file], **k); out[f"{lib}: {times} times"] = {**end, "requests": len(log), "back to the model": tail(log)[0].get("content") if len(log) > 1 else None}
    return out


def limits():
    """A model that never stops asking: after how many requests does each library stop, with nothing set?"""
    from smolagents import CodeAgent, LogLevel, OpenAIModel, tool
    out = {}; rep = lambda k, b: {"calls": [("read_file", {"path": f"{k}.txt"})]}
    for lib, run in (("pai", prun), ("oai", orun)): a, log = address(rep); out[lib] = {**run(a, [read_file]), "requests": len(log)}
    from smolbox import Boxed
    a, log = address(lambda k, b: {"text": "<code>\nprint(1)\n</code>"}); project = S.copy_project(WORLD / "project", tempfile.mkdtemp(prefix="finch_"))
    out["smol"] = {**attempt(lambda: CodeAgent(tools=[tool(read_file)], model=OpenAIModel("small", api_base=a, api_key="none"), executor=Boxed(project), verbosity_level=LogLevel.OFF).run("Go.")), "requests": len(log)}; shutil.rmtree(project.parent); return out


def together():
    """Two calls in one reply: does the second wait for the first?"""
    out = {}
    def slow() -> str:
        """Take a while."""
        t.append(["slow begins", time.time()]); time.sleep(0.5); t.append(["slow ends", time.time()]); return "a"
    def fast() -> str:
        """Be quick."""
        t.append(["fast begins", time.time()]); return "b"
    rep = lambda k, b: {"calls": [("slow", {}), ("fast", {})]} if k == 0 else {"text": "done"}
    for lib, go in (("pai", lambda a: prun(a, [slow, fast])), ("pai, sequential", lambda a: prun(a, [Tool(slow, sequential=True), Tool(fast, sequential=True)])), ("oai", lambda a: orun(a, [slow, fast])), ("oai, one at a time", lambda a: orun(a, [slow, fast], config=oa.RunConfig(tracing_disabled=True, tool_execution=oa.ToolExecutionConfig(max_function_tool_concurrency=1))))):
        t = []; a, log = address(rep); go(a); t.sort(key=lambda x: x[1]); out[lib] = [x[0] for x in t]
    return out


def reports():
    """A final report of the wrong shape, then a right one, or never a right one."""
    good = {"file": "kiosk/money.py", "cause": "No leading zero.", "solved": True}; bad = {"file": "kiosk/money.py", "solved": "probably"}; out = {}
    for route, kind in (("tool", ToolOutput), ("native", NativeOutput), ("prompt", PromptedOutput)):
        for wrong in (1, 9):
            def rep(k, b): r = bad if k < wrong else good; return {"calls": [("final_result", r)]} if route == "tool" else {"text": json.dumps(r)}
            a, log = address(rep); end = prun(a, [read_file], output_type=kind(Report)); out[f"pai, {route}: wrong {wrong} times"] = {**end, "requests": len(log), "back to the model": tail(log)[0].get("content") if len(log) > 1 else None}
    for wrong in (0, 1):
        a, log = address(lambda k, b: {"text": json.dumps(bad if k < wrong else good)}); out[f"oai, output_type: wrong {wrong} times"] = {**orun(a, [read_file], output_type=Report), "requests": len(log), "response_format": log[0]["request"].get("response_format")}
    a, log = address(lambda k, b: {"text": "I have repaired it."} if k == 0 else {"calls": [("final_result", good)]}); out["pai, tool: prose instead of a call"] = {**prun(a, [read_file], output_type=ToolOutput(Report)), "requests": len(log), "back to the model": tail(log)[0].get("content"), "tool_choice": log[0]["request"].get("tool_choice")}
    return out


CRASH = '''
import asyncio, os, sys
sys.path[:0] = [%r, %r]
import agents as oa, openai
def send(text: str) -> str:
    """Send a message."""
    open(sys.argv[2] + ".sent", "a").write(text + "\\n"); os._exit(9)
a = oa.Agent(name="finch", model=oa.OpenAIChatCompletionsModel(model="small", openai_client=openai.AsyncOpenAI(base_url=sys.argv[1], api_key="none")), tools=[oa.function_tool(send)])
asyncio.run(oa.Runner.run(a, "Send it.", session=oa.SQLiteSession("one", sys.argv[2]), run_config=oa.RunConfig(tracing_disabled=True)))
'''
def saved():
    """Agents SDK with a session file: the program is killed while a tool works. What stands in the file?"""
    folder = pathlib.Path(tempfile.mkdtemp(prefix="saved_")); db = folder / "s.db"; a, log = address(lambda k, b: {"calls": [("send", {"text": "hello"})]})
    p = subprocess.run([sys.executable, "-B", "-c", CRASH % (str(HERE), str(WORLD)), a, str(db)], capture_output=True, text=True, timeout=60); rows = [json.loads(x[0]) for x in sqlite3.connect(db).execute("select message_data from agent_messages order by id")]
    out = {"exit": p.returncode, "message sent": (folder / "s.db.sent").exists(), "in the file": rows, "stderr": p.stderr[-300:]}; shutil.rmtree(folder); return out


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True); f = OUT / "probes.json"; done = json.loads(f.read_text()) if f.exists() else {}
    for k in sys.argv[1:] or ("tiny", "arguments", "names", "limits", "together", "reports", "saved"): done[k] = globals()[k](); print("==", k); print(json.dumps(done[k], indent=1)[:9000])
    f.write_text(json.dumps(done, indent=1))
