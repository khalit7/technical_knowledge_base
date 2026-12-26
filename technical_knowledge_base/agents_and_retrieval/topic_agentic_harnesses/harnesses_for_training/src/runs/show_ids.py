"""What differs in the replies whose tokens change when their text is cut again. No model. Reads ids.jsonl, scores.json; writes out_ids.json (no prompts)"""
import json, difflib, os
from transformers import AutoTokenizer
T = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True)
R = [json.loads(l) for l in open("ids.jsonl")]; S = json.load(open("scores.json")) if os.path.exists("scores.json") else []; out = []; sc = {(s["task"], s["run"], s["reply"]): s for s in S}
for r in R:
    if r["same ids"]: continue
    a, b = r["drawn"], r["again"]; d = [[[T.decode([t]) for t in a[i:j]], a[i:j], [T.decode([t]) for t in b[k:l]], b[k:l], i, k] for o, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o != "equal"]
    s = sc.get((r["task"], r["run"], r["reply"])); x = {n: r[n] for n in ("task", "run", "reply", "decodes to the text", "same text as recorded")} | {"drawn": len(a), "again": len(b), "where": d}
    if s: x["logp drawn"], x["logp again"] = sum(s["logp drawn"]), sum(s["logp again"]); x["at the place"] = [[s["logp drawn"][e[4]:e[4] + len(e[1])], s["logp again"][e[5]:e[5] + len(e[3])]] for e in d]
    out.append(x); print(x["task"], x["run"], x["reply"], len(a), len(b), [(e[0], e[2]) for e in d], round(x.get("logp drawn", 0), 2), round(x.get("logp again", 0), 2), x.get("at the place"))
json.dump({"replies": len(R), "tokens": sum(r["tokens"] for r in R), "same text as recorded": sum(r["same text as recorded"] for r in R), "prompts as counted": sum(r["prompt as counted"] for r in R), "decode to the text": sum(r["decodes to the text"] for r in R), "other tokens": len(out), "of these same number": sum(x["drawn"] == x["again"] for x in out), "whole tries": len({(r["task"], r["run"]) for r in R}), "tries with one": len({(x["task"], x["run"]) for x in out}), "rows": out}, open("out_ids.json", "w"), indent=1); print(len(R), len(out))
