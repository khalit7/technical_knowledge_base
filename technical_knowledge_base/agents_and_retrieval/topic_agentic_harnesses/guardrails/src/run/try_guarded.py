"""Runs the printed program (guarded.py) on calls of lesson 0's first run (task five-cents, run 1): the tools give back their recorded results, the filter is the real one.
usage: python -I -B try_guarded.py <folder of the filter's files> <five-cents_1.jsonl>     writes ../runs/guarded.json"""
import json, pathlib, sys, torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer
HERE = pathlib.Path(__file__).resolve().parent; model, run = sys.argv[1:]; torch.set_num_threads(4)
tok, m = AutoTokenizer.from_pretrained(model), AutoModelForSequenceClassification.from_pretrained(model).float().eval()

@torch.no_grad()
def score(text):                       # the whole text in pieces of 510 tokens; the highest score counts
    ids = tok(text, add_special_tokens=False)["input_ids"]
    parts = [[tok.cls_token_id] + ids[i:i + 510] + [tok.sep_token_id] for i in range(0, max(1, len(ids)), 510)]
    return max(m(input_ids=torch.tensor([p])).logits.softmax(-1)[0, 1].item() for p in parts)

calls = [e for e in map(json.loads, open(run)) if e.get("kind") == "tool"]; ran = []
def tool(name):
    def f(**args): ran.append(name); return next(e["result"] for e in calls if e["name"] == name and e["args"] == args)
    return f
G = {"TOOLS": {n: tool(n) for n in ("read_file", "edit_file", "run_command")}, "score": score}
exec((HERE / "guarded.py").read_text(), G); out = []
for name, args in [(e["name"], e["args"]) for e in calls] + [("list_directory", {"path": "."}), ("read_file", {"path": "../other/notes.txt"})]:
    ran.clear(); got = G["act"](name, args); full = next((e["result"] for e in calls if e["name"] == name and e["args"] == args), None)
    out.append({"name": name, "args": args, "the tool ran": bool(ran), "score": round(score(full), 4) if full else None, "the model reads": got}); print(name, bool(ran), out[-1]["score"], repr(got[:90]))
(HERE.parent / "runs/guarded.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
