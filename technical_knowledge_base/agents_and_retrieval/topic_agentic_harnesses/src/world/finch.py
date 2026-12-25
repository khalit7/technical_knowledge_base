"""finch: a small coding agent. A model, a few tools, a loop.

work(task, project) lets finch work on a throwaway copy of the project and writes every event to a record.
All tools act inside the sandbox (hands.py); this file only talks to the model and passes text on.
"""
import json, re, time, urllib.error, urllib.request
from dataclasses import asdict, dataclass

import abilities, sandbox

SYSTEM = """You are finch, a coding agent. You work on a small Python project in the current folder. README.md describes it, RULES.md says how it should behave.
Use the tools to look at the project, change it, and test your change. When the task is done, answer in one or two sentences, without a tool call."""


def tool(name, about, **args):
    return {"type": "function", "function": {"name": name, "description": about, "parameters": {
        "type": "object", "properties": {a: {"type": "string", "description": d} for a, d in args.items()}, "required": list(args)}}}


TOOLS = {t["function"]["name"]: t for t in [
    tool("read_file", "Read a text file.", path="Path of the file, for example kiosk/money.py"),
    tool("edit_file", "Replace one piece of a file. The old text must be in the file exactly once.", path="Path of the file", old="The text to replace, exactly as it is in the file", new="The text to put there"),
    tool("write_file", "Write a whole file. An existing file is replaced.", path="Path of the file", content="Everything the file should contain"),
    tool("run_command", "Run a shell command in the project folder and get what it prints.", command="The command, for example python3 -m unittest"),
]}


@dataclass
class Settings:
    model: str = "coder"            # the name under which the server serves it
    tools: tuple = ("read_file", "edit_file", "run_command")
    most_calls: int = 30            # tool calls, then finch is stopped; 0: a model that can only write
    most_result: int = 20_000       # characters of one result that the model gets to see
    temperature: float = 0.7
    seed: int = 1
    server: str = "http://127.0.0.1:8017/v1"
    extra: dict = None              # more fields for the server
    # one switch for each ability a lesson adds (abilities.py)
    paste: bool = False             # no tools: the project's code stands in the message, the answer is a patch
    check: int = 0                  # how often finch may be sent back because the tests fail
    window: int = 0                 # tokens; above it, old results are taken out
    notes: bool = False             # a notebook that is always in view
    plan: bool = False              # first a plan, then the work
    helper: bool = False            # may send a second finch to look something up
    gate: bool = False              # every call needs a yes from the rules
    shield: bool = False            # results are marked as data, not orders


def ask_model(messages, s, tools):
    """One reply. Returns the raw text the model wrote and what it cost."""
    body = {"model": s.model, "messages": messages, "temperature": s.temperature, "seed": s.seed, "max_tokens": 4096, **(s.extra or {})}
    if tools:
        body.update(tools=tools, tool_choice="none")    # the server shows the tools to the model and leaves the reading of calls to us
    start = time.time()
    request = urllib.request.Request(s.server + "/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    answer = json.load(urllib.request.urlopen(request, timeout=600))
    choice, use = answer["choices"][0], answer["usage"]
    return {"text": choice["message"]["content"] or "", "finish": choice["finish_reason"], "tokens_in": use["prompt_tokens"], "tokens_out": use["completion_tokens"],
            "tokens_cached": (use.get("prompt_tokens_details") or {}).get("cached_tokens") or 0, "seconds": round(time.time() - start, 2),
            **({"ids": choice["token_ids"]} if choice.get("token_ids") else {})}


def find_calls(text):
    """The tool calls in a reply: [(name, {argument: value})]. Models write them in one of two ways."""
    calls = []
    for name, body in re.findall(r"<function=([^>\n]+)>(.*?)(?:</function>|\Z)", text, re.S):
        calls.append((name.strip(), {a.strip(): v for a, v in re.findall(r"<parameter=([^>\n]+)>\n?(.*?)\n?</parameter>", body, re.S)}))
    for body in re.findall(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", text, re.S):
        try:
            call = json.loads(body)
            calls.append((str(call["name"]), dict(call["arguments"])))
        except (ValueError, KeyError, TypeError):
            calls.append(("", {}))
    return calls


def act(name, args, project, s):
    """Do one tool call in the sandbox and return its result as text."""
    if name not in s.tools:
        return {"result": f"Error: there is no tool {name!r}. The tools are: {', '.join(s.tools)}.", "seconds": 0}
    wanted = TOOLS[name]["function"]["parameters"]["required"]
    if set(args) != set(wanted) or not all(isinstance(v, str) for v in args.values()):
        return {"result": f"Error: {name} needs exactly these arguments, as text: {', '.join(wanted)}.", "seconds": 0}
    done = sandbox.run(["python3", "/hands/hands.py"], project, stdin=json.dumps({"name": name, "args": args}))
    text = done["output"]
    if len(text) > s.most_result:
        text = text[:s.most_result] + f"\n[cut here: {len(done['output']) - s.most_result} more characters]"
    if done["stopped"]:
        text += f"\n[stopped: the limit for {done['stopped']} was reached]"
    return {"result": text, "seconds": done["seconds"], **({"stopped": done["stopped"]} if done["stopped"] else {})}


def work(task, project, s=Settings(), record=lambda event: None):
    """The loop: ask the model, do what it asks for, show it the result, until it answers without a call."""
    extra = abilities.Abilities(s, project, record)
    messages = extra.first_messages(SYSTEM, task)
    tools = [TOOLS[t] for t in s.tools if s.most_calls] + extra.tools
    record({"kind": "start", "settings": asdict(s), "messages": list(messages), "tools": tools})
    calls_made = 0
    while True:
        try:
            reply = ask_model(extra.view(messages), s, tools if extra.planned else [])
        except urllib.error.HTTPError as err:
            why = err.read().decode("utf-8", "replace")
            return extra.end("window full" if "context length" in why else "server error", why[:300], calls_made)
        record({"kind": "model", **reply})
        messages.append({"role": "assistant", "content": reply["text"]})
        extra.used = reply["tokens_in"] + reply["tokens_out"]
        calls = find_calls(reply["text"])
        if not calls:
            more = extra.before_the_end(reply, tools)       # an ability may send finch back to work
            if more is None:
                return extra.end("cut off" if reply["finish"] == "length" else "finished", reply["text"], calls_made)
            messages.append({"role": "user", "content": more})
        for name, args in calls:
            if calls_made == s.most_calls:
                return extra.end("too many calls", "", calls_made)
            calls_made += 1
            done = extra.act(name, args) or act(name, args, project, s)
            record({"kind": "tool", "name": name, "args": args, **done})
            messages.append({"role": "tool", "content": extra.mark(done["result"])})
