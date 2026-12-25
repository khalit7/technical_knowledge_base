"""First replies in several set-ups. usage: python3 -B first.py <set-up> <practice|test> [runs]   Writes records/<set-up>_<set>.jsonl"""
import dataclasses, json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import finch
HERE = pathlib.Path(__file__).resolve().parent
WHO = "You are finch, a coding agent. You work on a small Python project in the current folder. README.md describes it, RULES.md says how it should behave.\nFind out what has to be changed. Look at the files you need, do not guess. Then say in one or two sentences what has to be changed.\n"
SAY = {
 "words": WHO + "You can read the files of the project. When you want to see a file, ask for it, and you will get its text.",
 "form": WHO + 'You can read the files of the project. When you want to see a file, write one line of exactly this form, and nothing after it:\nCALL {"name": "read_file", "arguments": {"path": "README.md"}}\nYou will then get the text of the file.',
 "trained": WHO + "You can read the files of the project.",
 "result": WHO + 'You can read the files of the project. When you want to see a file, write one line of exactly this form:\nCALL {"name": "read_file", "arguments": {"path": "README.md"}}\nThe next lines will be RESULT and the text of the file.',
}
A = "You do not see the files yet. "
FORM = 'CALL {"name": "read_file", "arguments": {"path": "README.md"}}'
SAY |= {
 "words2": WHO + A + "You can read them one at a time: say which file you want to see, and you will get its text.",
 "form2": WHO + A + "You can read them one at a time: to see a file, answer with exactly one line of this form, and you will get its text:\n" + FORM,
 "form3": WHO + A + "You can read them one at a time with the tool read_file. To use it, answer with one line of exactly this form and nothing else:\n" + FORM + "\nYou will get the text of the file. When you know enough, answer without such a line.",
 "trained2": WHO + A + "You can read them.",
}
SAY["nostop2"] = SAY["trained2"]
SAY["nostop"] = SAY["trained"]; SAY["formnostop"] = SAY["form"]
# third version (2026-12-25, after the reviews): OUR form with the makers' instructions rewritten line by line for our line; the same description line, the same place in front of our own text
LONG = """# Tools

You have access to the following functions:

<tools>
""" + json.dumps(finch.TOOLS["read_file"]) + """
</tools>

If you choose to call a function ONLY reply in the following format with NO suffix:

CALL {"name": "example_function_name", "arguments": {"example_parameter_1": "value_1", "example_parameter_2": "This is the value for the second parameter\\nthat can span\\nmultiple lines"}}

<IMPORTANT>
Reminder:
- Function calls MUST follow the specified format: a line that begins with the word CALL, followed on the same line by one JSON object with "name" and "arguments"
- Required parameters MUST be specified
- You may provide optional reasoning for your function call in natural language BEFORE the function call, but NOT after
- If there is no function call available, answer the question like normal with your current knowledge and do not tell the user about function calls
</IMPORTANT>

"""
SAY["long"] = LONG + SAY["trained"]
OFF = {"chat_template_kwargs": {"enable_thinking": False}}
def raw(name, t, run):
    """No chat marks at all: one running text, as agents were built before models were trained for calls."""
    import urllib.request
    text = SAY["result"] + "\n\nTask: " + t["text"] + "\n\n"
    body = {"model": "small", "prompt": text, "temperature": 0.7, "seed": run, "max_tokens": 700}
    if name == "rawstop": body["stop"] = ["\nRESULT"]
    a = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8018/v1/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=600))
    c = a["choices"][0]; return {"task": t["name"], "run": run, "text": c["text"], "finish": c["finish_reason"], "tokens_in": a["usage"]["prompt_tokens"], "tokens_out": a["usage"]["completion_tokens"]}
def one(name, t, run):
    if name.startswith("raw"): return raw(name, t, run)
    extra = {**OFF, "max_tokens": 700}
    if "nostop" in name: extra |= {"ignore_eos": True, "skip_special_tokens": False}
    s = finch.Settings(model="small", server="http://127.0.0.1:8018/v1", seed=run, extra=extra)
    m = [{"role": "system", "content": SAY[name]}, {"role": "user", "content": t["text"]}]
    r = finch.ask_model(m, s, [finch.TOOLS["read_file"]] if name.startswith(("trained", "nostop")) else [])
    return {"task": t["name"], "run": run, **{k: r[k] for k in ("text", "finish", "tokens_in", "tokens_out", "seconds")}}
if __name__ == "__main__":
    name, which, runs = sys.argv[1], sys.argv[2], int((sys.argv + ["5"])[3])
    tasks = [t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == which]
    with ThreadPoolExecutor(16) as ex: rows = list(ex.map(lambda j: one(name, *j), [(t, r) for r in range(1, runs + 1) for t in tasks]))
    (HERE / f"records/{name}_{which}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(name, which, len(rows))
