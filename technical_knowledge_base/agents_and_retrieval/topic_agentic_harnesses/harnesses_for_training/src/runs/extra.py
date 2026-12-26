"""Looked at after the plan: the tiny run token by token, one group, the message that takes tokens out of the past. No model. Writes extra.json"""
import json, os, pathlib, sys, collections
W = pathlib.Path(os.environ.get("WORLD") or pathlib.Path(__file__).resolve().parents[2] / "src/world"); sys.path.insert(0, str(W)); sys.dont_write_bytecode = True
from transformers import AutoTokenizer
T = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True); enc = lambda s: T.encode(s, add_special_tokens=False)
A = pathlib.Path.home() / "kb_data/agents"; read = lambda p: [json.loads(l) for l in open(p)]; out = {}
def view(m, tools, more=True): return T.apply_chat_template(m, tools=tools, add_generation_prompt=more, enable_thinking=False, tokenize=False)
ev = read(A / "world/records/loop_small/five-cents_1.jsonl"); m = list(ev[0]["messages"]); parts = [["standing text and tools", len(enc(view(m, ev[0]["tools"]))) - len(enc(m[1]["content"]))], ["task", len(enc(m[1]["content"]))]]
for e in ev[1:]:
    if e["kind"] == "model": parts.append(["model", e["tokens_out"], e["text"]]); m.append({"role": "assistant", "content": e["text"]})
    if e["kind"] == "tool": parts.append(["result", len(enc(e["result"].strip())), e["result"]]); m.append({"role": "tool", "content": e["result"]})
whole = len(enc(view(m, ev[0]["tools"], False))) - 1; out["standing text"] = m[0]["content"]; out["task text"] = m[1]["content"]; out["tiny"] = {"parts": parts, "whole": whole, "marks": whole - sum(p[1] for p in parts)}
# a message of the user in the middle: what the template does to the replies before it
a = m[:]; b = m + [{"role": "user", "content": "Not finished: the tests fail."}]; x, y = enc(view(a, None, False)), enc(view(b, None)); k = next(i for i in range(len(x)) if x[i] != y[i]); out["message in the middle"] = {"tokens before it": len(x), "the same up to": k, "gone from the past": len(x) - (len(y) - (len(enc(view([{"role":"user","content":"q"},{"role":"user","content":"Not finished: the tests fail."}],None))) - len(enc(view([{"role":"user","content":"q"}],None,False))))), "replies": sum(q["role"] == "assistant" for q in m)}; out["text there"] = [T.decode(x[k-6:k+6]), T.decode(y[k-6:k+6])]
rows = [json.loads(l) for l in open("tries.json")][0]; g = collections.defaultdict(list)
for t in rows: g[t["task"]].append([t["run"], t["passed"], t["model"], t["whole"], t["why"], t["calls"], t["old"], t["not clean"]])
out["groups"] = {k: sorted(v) for k, v in g.items()}
json.dump(out, open("extra.json", "w"), indent=1); print(json.dumps({k: v for k, v in out.items() if k != "groups"}, indent=1)[:5000]); [print(k, [(t[1], t[2], t[5]) for t in v]) for k, v in out["groups"].items() if 0 < sum(t[1] for t in v) < 5]
