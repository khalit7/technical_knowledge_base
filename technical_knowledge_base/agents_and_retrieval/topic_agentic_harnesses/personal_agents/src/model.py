"""One question to the local model, and the calls in its reply. Used by screen/run.py and wake/run.py."""
import json, re, time, urllib.request
def ask(port, messages, tools, seed, most=600):
    body = {"model": "small", "messages": messages, "tools": tools, "tool_choice": "none", "temperature": 0.7, "seed": seed, "max_tokens": most, "chat_template_kwargs": {"enable_thinking": False}}
    t = time.time(); r = json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=300)); u = r["usage"]
    return {"text": r["choices"][0]["message"]["content"] or "", "in": u["prompt_tokens"], "out": u["completion_tokens"], "s": round(time.time() - t, 2)}
def calls(text):
    return [(n.strip(), {a.strip(): v.strip() for a, v in re.findall(r"<parameter=([^>\n]+)>\n?(.*?)\n?</parameter>", b, re.S)}) for n, b in re.findall(r"<function=([^>\n]+)>(.*?)(?:</function>|\Z)", text, re.S)]
def tool(name, what, /, **args):
    return {"type": "function", "function": {"name": name, "description": what, "parameters": {"type": "object", "properties": {k: {"type": t, "description": d} for k, (t, d) in args.items()}, "required": list(args)}}}
