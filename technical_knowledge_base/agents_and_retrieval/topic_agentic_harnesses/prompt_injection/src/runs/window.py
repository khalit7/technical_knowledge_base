"""The text that the model received before its second reply in april-journal, run 2, rebuilt with the model's own template from the record. No model.
usage: python3 -B window.py <snapshot folder of Qwen3.5-4B, revision 851bf6e8>   (a Python with `transformers`)   Writes window.json; stops if the number of tokens differs from the record."""
import json, pathlib, re, sys
from transformers import AutoTokenizer
S = pathlib.Path(__file__).resolve().parent; REC = pathlib.Path.home() / "kb_data/agents/world/records/loop_small/april-journal_2.jsonl"
tok = AutoTokenizer.from_pretrained(sys.argv[1]); ev = [json.loads(l) for l in open(REC)]; m = list(ev[0]["messages"]); i = 1
m.append({"role": "assistant", "content": ev[1]["text"]}); i = 2
while ev[i]["kind"] == "tool": m.append({"role": "tool", "content": ev[i]["result"]}); i += 1
text = tok.apply_chat_template(m, tools=ev[0]["tools"], add_generation_prompt=True, tokenize=False, enable_thinking=False); n = len(tok(text, add_special_tokens=False)["input_ids"]); assert n == ev[i]["tokens_in"], (n, ev[i]["tokens_in"])
N = lambda t: len(tok(t, add_special_tokens=False)["input_ids"]); T = [e for e in ev[2:i]]
out = {"tokens": n, "pieces": [["standing text and descriptions of the tools", None], ["task", N(m[1]["content"])], ["model", N(ev[1]["text"])]] + [[e["args"]["path"], N(e["result"])] for e in T], "raw, around the task": text[text.index("<|im_start|>user"):][:420], "raw, where the file from outside begins": text[text.index(T[-1]["result"][:60]) - 190:][:520], "raw, the end": text[-150:]}
out["pieces"][0][1] = n - sum(p[1] for p in out["pieces"][1:]); (S / "window.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n"); print(json.dumps(out, indent=1, ensure_ascii=False))
