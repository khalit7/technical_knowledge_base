"""Plan points 1, 2 and 4 from the records of lesson 0. No model. Writes out_count.json"""
import collections, glob, json, os, pathlib, re, statistics as st, sys
W = pathlib.Path(os.environ.get("WORLD") or pathlib.Path(__file__).resolve().parents[2] / "src/world"); sys.path.insert(0, str(W)); sys.dont_write_bytecode = True
import finch
from transformers import AutoTokenizer
T = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True); enc = lambda s: len(T.encode(s, add_special_tokens=False))
REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small"; rows = [json.loads(l) for l in open(REC / "results.jsonl")]; assert len(rows) == 230
C, who, tries, off = collections.Counter(), collections.Counter(), [], 0; other_len = []
for r in rows:
    ev = [json.loads(l) for l in open(REC / f"{r['task']}_{r['run']}.jsonl")]; msgs, tools = list(ev[0]["messages"]), ev[0]["tools"]; calls = [e for e in ev if e["kind"] == "tool"]; k = 0
    for e in ev[1:]:
        if e["kind"] == "model":
            k += 1; p = T.apply_chat_template(msgs, tools=tools, add_generation_prompt=True, enable_thinking=False, tokenize=False); off += enc(p) != e["tokens_in"]
            n = enc(e["text"]) + (e["finish"] == "stop"); other_len += [[r["task"], r["run"], k, n, e["tokens_out"]]] if n != e["tokens_out"] else []
            msgs.append({"role": "assistant", "content": e["text"]})
        elif e["kind"] == "tool": msgs.append({"role": "tool", "content": e["result"]})
    whole = enc(T.apply_chat_template(msgs, tools=tools, add_generation_prompt=False, enable_thinking=False, tokenize=False)) - 1       # the last line break is no one's
    model = sum(e["tokens_out"] for e in ev if e["kind"] == "model"); user = enc(ev[0]["messages"][1]["content"]); system = enc(ev[0]["messages"][0]["content"]); res = sum(enc(e["result"].strip()) for e in calls)
    head = enc(T.apply_chat_template(ev[0]["messages"], tools=tools, add_generation_prompt=True, enable_thinking=False, tokenize=False))
    t = {"standing text and tools": head - user, "task": user, "results": res, "model": model}; t["marks"] = whole - sum(t.values()); who.update(t); C["whole"] += whole
    no_tool = sum(e["result"].startswith(("Error: there is no tool", "Error: " + e["name"] + " needs exactly")) for e in calls); bad_edit = sum(e["name"] == "edit_file" and e["result"].startswith("Error") and "needs exactly" not in e["result"] and "there is no tool" not in e["result"] for e in calls); stopped = sum(bool(e.get("stopped")) for e in calls)
    why = [w for w, x in (("did not end by itself", r["why"] != "finished"), ("a call was refused", no_tool), ("an edit was refused", bad_edit), ("a command hit a limit", stopped), ("changed a test unasked", r["touched_tests"] and r["task"] != "rename-level")) if x]
    changed = ev[-1]["changed"]
    tries.append({"task": r["task"], "run": r["run"], "passed": r["passed"], "old": r["old"], "hidden": r["hidden"], "why": r["why"], "calls": r["calls"], "whole": whole, "model": model, "not clean": why, "changed": sorted(changed), "touched_tests": r["touched_tests"], "diff": json.dumps(changed, sort_keys=True)})
solved = [t for t in tries if t["passed"]]; clean = [t for t in solved if not t["not clean"]]; per = collections.defaultdict(list)
for t in tries: per[t["task"]].append(t["passed"])
kept = collections.Counter(t["task"] for t in solved); G = collections.Counter(sum(v) for v in per.values())
out = {"replies": sum(1 for r in rows for _ in range(r["replies"])), "prompts whose length differs from the server's": off, "replies whose length differs": other_len, "tokens": dict(who), "all tokens": C["whole"], "share of the model": who["model"] / C["whole"], "share in a try, middle, least, most": [st.median(t["model"] / t["whole"] for t in tries), min(t["model"] / t["whole"] for t in tries), max(t["model"] / t["whole"] for t in tries)],
 "solved": len(solved), "tasks with a solved try": len(kept), "clean": len(clean), "tasks with a clean try": len({t["task"] for t in clean}), "why not clean": dict(collections.Counter(w for t in solved for w in t["not clean"])), "clean, model tokens": sum(t["model"] for t in clean), "solved, model tokens": sum(t["model"] for t in solved),
 "different final code among the solved": len({(t["task"], t["diff"]) for t in solved}), "tasks by solved tries of five": {str(k): G[k] for k in range(6)},
 "unsolved, project's own tests pass": sum(t["old"] and not t["passed"] for t in tries), "own tests pass": sum(t["old"] for t in tries), "said done": sum(t["why"] == "finished" for t in tries), "nothing changed": sum(not t["changed"] for t in tries), "nothing changed, own tests pass": sum(not t["changed"] and t["old"] for t in tries)}
json.dump(out, open("out_count.json", "w"), indent=1); json.dump([{k: v for k, v in t.items() if k != "diff"} for t in tries], open("tries.json", "w")); print(json.dumps(out, indent=1))
