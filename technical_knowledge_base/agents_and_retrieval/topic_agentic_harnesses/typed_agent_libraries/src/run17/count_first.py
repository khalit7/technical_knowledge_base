"""Tokens of each library's first request, counted with the model's own chat template. usage: <python with transformers> -B count_first.py    Writes ../runs17/first_tokens.json"""
import json, pathlib
from transformers import AutoTokenizer
R = pathlib.Path(__file__).resolve().parent.parent / "runs17"; T = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True); out = {}
flat = lambda c: c if isinstance(c, str) else "".join(x["text"] for x in c)
for k, v in json.loads((R / "first.json").read_text()).items():
    m = [{**x, "content": flat(x["content"])} for x in v["messages"]]; n = lambda m, t: len(T.apply_chat_template(m, tools=t or None, add_generation_prompt=True, tokenize=True, enable_thinking=False, return_dict=False))
    try: out[k] = {"all": n(m, v.get("tools")), "without tools": n(m, None), "messages": len(m), "tools": [t["function"]["name"] for t in v.get("tools", [])], "other fields": {a: b for a, b in v.items() if a not in ("messages", "tools", "model")}}
    except Exception as e: out[k] = {"refused by the template": str(e), "messages": [x["role"] for x in m]}
(R / "first_tokens.json").write_text(json.dumps(out, indent=1)); [print(k, v) for k, v in out.items()]
