"""world_data.js: the tiny task (five-cents) as finch did it, for the browser, and out/tiny.json with the same record. No model, only its tokenizer.

usage: ~/kb_data/inference/venv_fast/bin/python -B make_data.py <coder|small>
The run shown is the lowest numbered one of the five that passed with the median number of calls. Tokens are counted with the model's own chat template; every count must equal the server's."""
import difflib, json, pathlib, statistics, sys
HERE = pathlib.Path(__file__).resolve().parent; BIG = pathlib.Path.home() / "kb_data/agents/world"; m = sys.argv[1]; L = BIG / "records" / f"loop_{m}"; TASK = "five-cents"
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained(BIG / "model_coder" if m == "coder" else "Qwen/Qwen3.5-4B", **({} if m == "coder" else {"revision": "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", "local_files_only": True}))
rows = [json.loads(x) for x in open(L / "results.jsonl")]; five = sorted((r for r in rows if r["task"] == TASK), key=lambda r: r["run"]); med = statistics.median(r["calls"] for r in five); pick = next(r for r in five if r["passed"] and r["calls"] == med)
ev = [json.loads(x) for x in open(L / f"{TASK}_{pick['run']}.jsonl")]; start, kw = ev[0], (ev[0]["settings"]["extra"] or {}).get("chat_template_kwargs", {})
def size(msgs, gen=False, tools=True):
    x = tok.apply_chat_template(msgs, tools=start["tools"] if tools else None, add_generation_prompt=gen, tokenize=False, **kw); return len(tok(x, add_special_tokens=False)["input_ids"])
msgs = list(start["messages"]); both = size(msgs); lead = size(msgs, True) - both
alone = [{"role": "system", "content": msgs[0]["content"]}, {"role": "user", "content": ""}]; empty = size(alone)
no_tools = size(alone, tools=False); standing = empty - 0; task_tokens = both - empty; user_frame = no_tools - len(tok(tok.apply_chat_template(alone, tools=None, tokenize=False, **kw).rsplit("<|im_start|>user", 1)[0], add_special_tokens=False)["input_ids"])
replies, now = [], both
for e in ev[1:]:
    if e["kind"] == "model":
        if now + lead != e["tokens_in"]: raise SystemExit(f"tokens differ: counted {now + lead}, server {e['tokens_in']}")
        ids = tok(e["text"], add_special_tokens=False)["input_ids"]
        if len(ids) + 1 != e["tokens_out"]: raise SystemExit(f"the reply has {len(ids)} tokens and one end mark, the server says {e['tokens_out']}")
        msgs.append({"role": "assistant", "content": e["text"]}); new = size(msgs)
        replies.append({"text": e["text"], "calls": [], "tokens_in": e["tokens_in"], "tokens_cached": e["tokens_cached"], "tokens_out": e["tokens_out"], "seconds": e["seconds"], "after": new - now - e["tokens_out"], "pieces": [tok.decode([i]) for i in ids]}); now = new
    if e["kind"] == "tool":
        msgs.append({"role": "tool", "content": e["result"]}); new = size(msgs); replies[-1]["calls"].append({"name": e["name"], "args": e["args"], "result": e["result"], "result_tokens": new - now, "seconds": e["seconds"]}); now = new
f = "kiosk/money.py"; a = (BIG / "tasks" / TASK / "start" / f).read_text().splitlines(); changed = ev[-1]["changed"]
if list(changed) != [f]: raise SystemExit("finch changed other files: " + str(list(changed)))
b = [x for x in replies if any(c["name"] == "edit_file" for c in x["calls"])]; text = "\n".join(a) + "\n"
for r in b:
    for c in r["calls"]:
        if c["name"] == "edit_file" and c["result"].startswith("Changed"): text = text.replace(c["args"]["old"], c["args"]["new"])
new, lines, i, j = text.splitlines(), [], 0, 0
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, new, autojunk=False).get_opcodes():
    if tag == "equal": lines += [[" ", i1 + n + 1, a[i1 + n]] for n in range(i2 - i1)]
    else: lines += [["-", n + 1, a[n]] for n in range(i1, i2)] + [["+", n + 1, new[n]] for n in range(j1, j2)]
near = [n for n, x in enumerate(lines) if x[0] != " "]; lines = lines[max(0, near[0] - 6):near[-1] + 2]
D = {"model": {"coder": "Qwen3-Coder-30B-A3B-Instruct, 4 bits", "small": "Qwen3.5-4B"}[m], "run": pick["run"], "window": 32768, "task": {"name": TASK, "text": start["messages"][1]["content"], "tokens": task_tokens + user_frame}, "system": {"text": start["messages"][0]["content"], "tokens": no_tools - user_frame + lead},
     "tools": [{"name": t["function"]["name"], "about": t["function"]["description"], "args": {k: v["description"] for k, v in t["function"]["parameters"]["properties"].items()}} for t in start["tools"]], "tools_tokens": empty - no_tools, "replies": replies, "change": {"file": f, "lines": lines}, "passed": ev[-1]["passed"]}
total = D["system"]["tokens"] + D["tools_tokens"] + D["task"]["tokens"]
if total != replies[0]["tokens_in"]: raise SystemExit(f"parts {total}, server {replies[0]['tokens_in']}")
(HERE / "out/tiny.json").write_text(json.dumps(D, indent=1)); (HERE / "world_data.js").write_text("// Written by make_data.py: finch on the tiny task, recorded. Do not edit.\nwindow.FNW_DATA=" + json.dumps(D, separators=(",", ":")).replace("</", "<\\/") + ";\n")
print("OK", D["model"], "run", D["run"], "replies", len(replies), "calls", sum(len(r["calls"]) for r in replies), "tokens in", [r["tokens_in"] for r in replies], "standing", D["system"]["tokens"], "+ tools", D["tools_tokens"], "+ task", D["task"]["tokens"])
