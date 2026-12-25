"""The round trip of the printed program with everything the page quotes: rendered prompts, token counts, the pieces of the call. Needs the raw server and the tokenizer.
usage: ~/kb_data/inference/venv_fast/bin/python -B roundtrip.py   Writes roundtrip.json"""
import json, pathlib, urllib.request
from transformers import AutoTokenizer
H = pathlib.Path(__file__).resolve().parent; D = H / "demo"
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True)
TOOLS = json.load(open(D / "tools.json")); FILES = {str(p.relative_to(D)): p.read_text() for p in (D / "kiosk").rglob("*.py")}
def ask(messages, **more):
    body = {"model": "small", "messages": messages, "temperature": 0, "tools": TOOLS, "tool_choice": "none", "chat_template_kwargs": {"enable_thinking": False}, "return_token_ids": True, **more}
    return json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8018/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})))
def show(messages, tools=TOOLS, gen=True): return tok.apply_chat_template(messages, tools=tools, add_generation_prompt=gen, tokenize=False, enable_thinking=False)
n = lambda s: len(tok(s, add_special_tokens=False)["input_ids"])
m = [{"role": "user", "content": "format_money(5) in kiosk/money.py returns '0.5'. Five cents should be '0.05'. Which line is wrong?"}]
a = ask(m); p1 = show(m); first = a["choices"][0]["message"]["content"]; ids = a["choices"][0]["token_ids"]
assert n(p1) == a["usage"]["prompt_tokens"], (n(p1), a["usage"])
m2 = m + [{"role": "assistant", "content": first}, {"role": "tool", "content": FILES["kiosk/money.py"]}]; b = ask(m2); p2 = show(m2); assert n(p2) == b["usage"]["prompt_tokens"]
plain = ask(m, tools=None, tool_choice=None) if False else None
out = {"prompt1": p1, "tokens1": n(p1), "tokens1_without_tools": n(show(m, None)), "reply1": first, "ids1": ids, "pieces1": [tok.decode([i]) for i in ids], "finish1": a["choices"][0]["finish_reason"], "stop1": a["choices"][0].get("stop_reason"),
       "prompt2": p2, "tokens2": n(p2), "reply2": b["choices"][0]["message"]["content"], "out2": b["usage"]["completion_tokens"], "is_prefix": p2.startswith(p1), "result_tokens": n(FILES["kiosk/money.py"]), "eos": [tok.eos_token, tok.eos_token_id]}
json.dump(out, open(H / "roundtrip.json", "w"), indent=1); print({k: v for k, v in out.items() if not k.startswith("prompt")}); print(p2[len(p1) - 40:][:400]); print(p2[-300:])
