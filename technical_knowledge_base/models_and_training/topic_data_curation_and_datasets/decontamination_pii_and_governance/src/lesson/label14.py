"""Lesson 9: the kinds of the flagged pairs again, with a larger local model, Qwen2.5-14B-Instruct (Hugging Face transformers,
bfloat16, greedy, card 1), because the 7B labeller agreed with itself on few pairs and gave no pair the kind copy.
Same decision-list prompt as gen2.py, asked twice (questions in two orders). Writes gen/labels14.json.
usage (inference venv, card 1): label14.py"""
import os, sys, json, time, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import gen2, items as I
M = os.environ.get("L14_MODEL", "Qwen/Qwen2.5-14B-Instruct"); DEV = os.environ.get("L14_DEV", "cuda:0"); NMAX = int(os.environ.get("L14_N", "100000"))
OUT = os.path.expanduser("~/kb_data/data/l9/gen")
t0 = time.time()
tk = AutoTokenizer.from_pretrained(M); m = AutoModelForCausalLM.from_pretrained(M, torch_dtype=torch.bfloat16).to(DEV).eval()
rev = getattr(m.config, "_commit_hash", None)
its = I.items(); key = {(x["test"], x["k"]): x for x in its}
pairs = json.load(open(f"{OUT}/pairs_to_label.json"))[:NMAX]
for p in pairs:
    x = key[(p["test"], p["k"])]; p["q"], p["a"] = x["question"], x["answer"]
res = {}
for name, order in (("fwd", gen2.STEPS), ("rev", gen2.STEPS[:5][::-1] + gen2.STEPS[5:])):
    outs = []
    for p in pairs:
        enc = tk.apply_chat_template([{"role": "user", "content": gen2.prompt(p, order)}], add_generation_prompt=True, return_tensors="pt", return_dict=True)
        ids = enc["input_ids"].to(DEV)
        with torch.no_grad(): o = m.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=6, do_sample=False)
        outs.append(gen2.word(tk.decode(o[0, ids.shape[1]:], skip_special_tokens=True)))
    res[name] = outs
labs = [dict(id=p["id"], fwd=f, rev=r, label=f if f == r else "unsure") for p, f, r in zip(pairs, res["fwd"], res["rev"])]
agree = sum(f == r for f, r in zip(res["fwd"], res["rev"]))
json.dump(dict(model=M, revision=rev, prompt=gen2.HEAD, steps=gen2.STEPS, seconds=round(time.time() - t0, 1), agree=agree, n=len(pairs), labels=labs),
          open(f"{OUT}/labels14.json" if NMAX > 1000 else "/dev/null", "w"), indent=0)
import collections
print("labels14", len(labs), "agree", agree, dict(collections.Counter(l["label"] for l in labs)), round(time.time() - t0), "s", flush=True)
