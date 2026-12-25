"""One try, continued in each way: what stands in the window, message by message, with its length in tokens. Writes example.json for the page.
usage: python3 -B example.py <prefix of the labels> <task> <run> <run of the try with notes, which starts from the beginning and so is another try>      (needs the model's tokenizer; no model, no network)"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import long as L, finch
R = pathlib.Path.home() / "kb_data/agents/l7/records"; pre, task, run, nrun = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); RUN = lambda l: nrun if l == "notes" else run
TOOLS = [finch.TOOLS[t] for t in finch.Settings(model="small", server="").tools]
ev = lambda l: [json.loads(x) for x in (R / f"{pre}_{l}" / f"{task}_{RUN(l)}.jsonl").read_text().splitlines()]
rows = lambda l: next((r for r in map(json.loads, (R / f"{pre}_{l}" / "results.jsonl").read_text().splitlines()) if (r["task"], r["run"]) == (task, RUN(l))), None)

def name(call): n, a = call; return n + " " + str(a.get("path") or a.get("command") or a.get("text") or "")
def items(messages, tools=TOOLS):
    """[kind, name, tokens, characters] of each message; the tokens are the growth of the request when the message is added."""
    out, before, waiting = [], 0, []
    for i, m in enumerate(messages):
        n = L.tokens(messages[:i + 1], tools) if m["role"] != "system" else len_front(messages, tools)
        calls = finch.find_calls(m["content"]) if m["role"] == "assistant" else []
        if m["role"] == "assistant": waiting = list(calls); label = ("model: " + " + ".join(name(c) for c in calls)) if calls else "model: text"
        elif m["role"] == "tool": label = "result: " + (name(waiting.pop(0)) if waiting else "?")
        elif m["role"] == "system": label = "standing text, tools"
        else: label = "task" if i == 1 else "program: reminder" if m["content"] == L.REMIND else "the notes" if "from NOTES.md" in m["content"] else "the summary"
        out.append(dict(k={"assistant": "model", "tool": "result", "system": "front", "user": "task" if i == 1 else "model"}[m["role"]], n=label, t=n - before, chars=len(m["content"]), gone=m["content"] == L.GONE)); before = n
    return out
def len_front(messages, tools):
    one = L.tokens(messages[:1] + [{"role": "user", "content": "x"}], tools); two = L.tokens(messages[:1] + [{"role": "user", "content": "x"}, {"role": "user", "content": "x"}], tools); return one - (two - one)

base = ev("base"); b = rows("base"); out = dict(task=task, run=run, run_with_notes=nrun, text=base[0]["messages"][1]["content"], base={k: b[k] for k in ("passed", "why", "calls", "tokens_in", "tokens_out", "largest")}, small=b["small"], ways={})
st = json.loads((pathlib.Path.home() / f"kb_data/agents/l7/states/{pre}_base/{task}_{run}_6000/state.json").read_text()); out["before"] = items(st["messages"]); out["before_tokens"] = L.tokens(st["messages"], TOOLS); out["calls_before"] = st["calls"]; out["shared_replies"] = sum(e["kind"] == "model" for e in st["events"])
steps = lambda es: [dict(kind=e["kind"], what=e.get("what"), tokens_in=e.get("tokens_in"), tokens_out=e.get("tokens_out"), name=e.get("name") and name((e["name"], e["args"])), result=(e.get("result") or "")[:400], text=(e.get("text") or "")[:1500]) for e in es if e["kind"] in ("model", "tool", "room", "end")]
out["base_steps"] = steps(base); out["small_events"] = b["small"] and b["small"].get("prompt")
for w in ("drop", "compact", "fresh", "notes"):
    if not (R / f"{pre}_{w}" / f"{task}_{RUN(w)}.jsonl").exists(): continue
    es, r = ev(w), rows(w); rooms = [e for e in es if e["kind"] == "room"]; d = {k: r[k] for k in ("passed", "why", "calls", "cuts", "tokens_in", "tokens_out", "largest")}
    d["rooms"] = [dict(before=e["before"], after=e["after"], calls=e["calls"], summary=e.get("summary"), notes=e.get("notes"), diff=e.get("diff"), items=items(e["messages"], TOOLS + ([L.NOTE] if w == "notes" else []))) for e in rooms]
    asks = [e for e in es if e["kind"] == "model" and e.get("what") == "summary"]; d["summary_calls"] = [dict(tokens_in=e["tokens_in"], tokens_out=e["tokens_out"]) for e in asks]
    d["steps"] = steps(es); out["ways"][w] = d
if out["ways"].get("notes", {}).get("rooms"):          # the window of the try with notes, just before its first cut, put together from the record
    es = ev("notes"); m = list(es[0]["messages"])
    for e in es[1:]:
        if e["kind"] == "room": break
        if e["kind"] == "model": m.append({"role": "assistant", "content": e["text"]})
        elif e["kind"] == "tool": m.append({"role": "tool", "content": e["result"]})
        elif e["kind"] == "remind": m.append({"role": "user", "content": L.REMIND})
    T = TOOLS + [L.NOTE]; assert L.tokens(m, T) == out["ways"]["notes"]["rooms"][0]["before"]; out["notes_before"] = items(m, T)
_s = st["messages"]; _k = L.last_step(_s); _r = _s[:len(_s) - len(_k)]; out["ask_tokens"] = L.tokens(_r + [{"role": "user", "content": L.ASK_SUMMARY}], TOOLS) - L.tokens(_r, TOOLS)
import finch as _f; _rules = (L.W / 'project/RULES.md').read_text().strip(); _old = 'README.md describes it, RULES.md says how it should behave.'; _u = [{'role': 'user', 'content': 'x'}]
out['rules'] = dict(chars=len((L.W / 'project/RULES.md').read_text()), tokens=L.tokens([{'role': 'system', 'content': _f.SYSTEM.replace(_old, 'README.md describes it. This is RULES.md, which says how it should behave:\n\n' + _rules + '\n')}] + _u, TOOLS) - L.tokens([{'role': 'system', 'content': _f.SYSTEM}] + _u, TOOLS))
(HERE / "example.json").write_text(json.dumps(out, indent=1)); print(json.dumps({k: v for k, v in out.items() if k not in ("ways", "base_steps")}, indent=0)[:3000]); print({w: (d["passed"], d["why"], d["calls"], [(x["before"], x["after"]) for x in d["rooms"]]) for w, d in out["ways"].items()})
