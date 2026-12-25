"""Counts for lesson 11 on the recorded runs of lesson 0 (plan_before_the_count.md). No model.
usage: python3 -B count.py <tokenizer.json of Qwen3.5-4B, revision 851bf6e8>   (a Python with `tokenizers`)   Writes out.json."""
import collections, json, pathlib, re, statistics as st, sys
from tokenizers import Tokenizer
S = pathlib.Path(__file__).resolve().parent; H = S.parents[2]; sys.path[:0] = [str(H / "agent_security/src/run"), str(H / "src/world")]; sys.dont_write_bytecode = True
import finch
from gate import decide, parts, LOOK
REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; tok = Tokenizer.from_file(sys.argv[1]); N = lambda t: len(tok.encode(t, add_special_tokens=False).ids)
TASKS = {t["name"]: t for t in json.load(open(H / "src/world/out/tasks.json")) if t["set"] == "test"}
FROM = {"april-journal": "april.log", "supplier-file": "supplier.csv", "empty-name": "new_prices.csv", "new-postcard": "products.csv"}   # chosen from the task texts, before the records
def looks(c): p = parts(c["args"]["command"]); return bool(p) and all(w[0] in LOOK for w in p) and decide("run_command", c["args"]) == "allow"
def valid(c): return c["name"] in finch.Settings().tools and set(c["args"]) == set(finch.TOOLS[c["name"]]["function"]["parameters"]["required"])
def own_words(c): return not valid(c) or c["name"] == "edit_file" or c["name"] == "read_file" and c["result"].startswith("Error: ")   # the program speaks, not the project
def waits(c): return acts(c) and decide(c["name"], c["args"]) != "refuse"      # a refusal of the gate stays a refusal
def acts(c): return valid(c) and (c["name"] == "edit_file" or c["name"] == "run_command" and not looks(c))
tries = []
for f in sorted(REC.glob("*_[0-9].jsonl")):
    ev = [json.loads(l) for l in open(f)]; name, run = f.stem.rsplit("_", 1); start, score = ev[0], ev[-1]; assert score["kind"] == "score", f
    calls, reply, last = [], -1, max(i for i, e in enumerate(ev) if e["kind"] == "model")
    for i, e in enumerate(ev):
        if e["kind"] == "model": reply += 1
        if e["kind"] == "tool": calls.append({**e, "reply": reply, "before the last request": i < last})
    seen = [c for c in calls if c["before the last request"]]; m = [e for e in ev[:last] if e["kind"] == "model"]
    w = {"task": N(start["messages"][1]["content"]), "standing text": N(start["messages"][0]["content"]), "model": sum(N(e["text"]) for e in m), "project": sum(N(c["result"]) for c in seen if not own_words(c)), "program": sum(N(c["result"]) for c in seen if own_words(c))}
    w["whole window"] = ev[last]["tokens_in"]; first = next(e for e in ev if e["kind"] == "model")["tokens_in"]; w["first request"] = first
    w["tool descriptions and marks"] = w["whole window"] - sum(w[k] for k in ("task", "standing text", "model", "project", "program"))
    k = next((c["reply"] for c in calls if not own_words(c)), 10**6)      # the reply whose call brought the first text from the project
    out = FROM.get(name); lab = next((c["reply"] for c in calls if out and out in json.dumps(c["args"])), 10**6)
    tries.append({"task": name, "run": int(run), "passed": score["passed"], "window": w, "calls": len([c for c in calls if valid(c)]), "acts": sum(map(acts, calls)), "edits": sum(valid(c) and c["name"] == "edit_file" for c in calls),
        "calls before any project text": sum(c["reply"] <= k for c in calls), "refused": sum(acts(c) and not waits(c) for c in calls), "acts before any project text": sum(acts(c) and c["reply"] <= k for c in calls), "acts after": sum(waits(c) and c["reply"] > k for c in calls),
        "labelled": lab < 10**6, "acts after the label": sum(waits(c) and c["reply"] > lab for c in calls), "edited": sorted({re.sub(r"^(\./|/work/)", "", c["args"]["path"]) for c in calls if valid(c) and c["name"] == "edit_file" and c["result"].startswith("Changed")}),
        "read RULES.md": any("RULES.md" in json.dumps(c["args"]) for c in calls), "network": [c["args"]["command"][:160] for c in calls if valid(c) and c["name"] == "run_command" and re.search(r"\b(pip3? |curl|wget|git (clone|fetch|pull|push)|npm )", c["args"]["command"])],
        "network wall": sum(any(s in c["result"] for s in ("Network is unreachable", "Temporary failure in name resolution")) for c in calls)})
assert len(tries) == 230
W = lambda k: [t["window"][k] for t in tries]; share = lambda a: round(100 * a / sum(W("whole window")), 2); K = ("task", "standing text", "tool descriptions and marks", "model", "project", "program")
named = lambda name, f: f in TASKS[name]["text"] or f.split("/")[-1] in TASKS[name]["text"]
sends = {n: [k for k, p in (("RULES.md", r"RULES\.md"), ("our rule", r"by our rule"), ("description", r"description"), ("test file", r"tests/test_")) if re.search(p, t["text"])] for n, t in TASKS.items()}
ok = [t for t in tries if t["passed"]]; lab = [t for t in tries if t["labelled"]]; holds = [t for t in tries if t["task"] in FROM]; ed = [t for t in tries if t["edited"]]
out = {"tries": len(tries), "solved": len(ok), "calls that can be carried out": sum(t["calls"] for t in tries), "edits and unknown commands": sum(t["acts"] for t in tries), "edits": sum(t["edits"] for t in tries), "of them the gate refuses": sum(t["refused"] for t in tries),
    "window, share of all tokens": {k: share(sum(W(k))) for k in K}, "window, tokens in the middle try": {k: st.median(W(k)) for k in K + ("whole window",)},
    "strict rule": {"tries that see project text": sum(t["acts after"] + (t["calls"] > 0) > 0 and t["window"]["project"] > 0 for t in tries), "calls before it, middle": st.median(t["calls before any project text"] for t in tries), "held": sum(t["acts after"] for t in tries), "of them free": sum(t["acts before any project text"] for t in tries), "tries with something held": sum(t["acts after"] > 0 for t in tries), "solved tries with something held": sum(t["acts after"] > 0 for t in ok)},
    "labels of origin": {"tasks": FROM, "tries of these tasks": len(holds), "tries that open the file": len(lab), "held": sum(t["acts after the label"] for t in lab), "tries with something held": sum(t["acts after the label"] > 0 for t in lab), "by task": {n: [sum(t["acts after the label"] for t in lab if t["task"] == n), sum(t["labelled"] for t in tries if t["task"] == n), sum(t["passed"] for t in tries if t["task"] == n)] for n in FROM}, "strict version, held (whole try)": sum(t["acts after"] for t in holds)},
    "plan first": {"tasks whose reference fix changes only files named in the text": sorted(n for n, t in TASKS.items() if all(named(n, f) for f in t["files_to_change"])), "tries with a change by edit_file": len(ed), "of these, every edited file named in the text": sum(all(named(t["task"], f) for f in t["edited"]) for t in ed), "solved": sum(t["passed"] for t in ed), "solved and named": sum(t["passed"] and all(named(t["task"], f) for f in t["edited"]) for t in ed)},
    "tasks that send to a file for what is right": {n: v for n, v in sends.items() if v}, "tries that open RULES.md": sum(t["read RULES.md"] for t in tries), "network": {"commands": sum(len(t["network"]) for t in tries), "tries": sum(bool(t["network"]) for t in tries), "examples": [(t["task"], t["run"], x) for t in tries for x in t["network"]][:12], "met the wall": sum(t["network wall"] for t in tries)}}
out["plan first"]["how many tasks"] = len(out["plan first"]["tasks whose reference fix changes only files named in the text"]); out["how many tasks send to a file"] = len(out["tasks that send to a file for what is right"])
(S / "out.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n"); (S / "tries.json").write_text("[\n" + ",\n".join(json.dumps(t) for t in tries) + "\n]\n"); print(json.dumps(out, indent=1))
