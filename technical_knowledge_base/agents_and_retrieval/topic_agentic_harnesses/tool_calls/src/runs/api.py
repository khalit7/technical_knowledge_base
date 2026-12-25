"""The same call as the API's fields: the server reads the call itself (needs serve_l1.sh start parser). Writes api.json"""
import json, pathlib, urllib.request
H = pathlib.Path(__file__).resolve().parent; TOOLS = json.load(open(H / "demo/tools.json"))
def ask(messages, **more):
    body = {"model": "small", "messages": messages, "temperature": 0, "tools": TOOLS, "tool_choice": "auto", "chat_template_kwargs": {"enable_thinking": False}, **more}
    return json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8018/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})))
m = [{"role": "user", "content": "format_money(5) in kiosk/money.py returns '0.5'. Five cents should be '0.05'. Which line is wrong?"}]
a = ask(m); r = a["choices"][0]["message"]; c = r["tool_calls"][0]
m2 = m + [{"role": "assistant", "content": r["content"], "tool_calls": r["tool_calls"]}, {"role": "tool", "tool_call_id": c["id"], "content": (H / "demo/kiosk/money.py").read_text()}]
b = ask(m2)
two = ask([{"role": "user", "content": "Read kiosk/money.py and kiosk/tax.py, both in one reply."}])
json.dump({"first": a, "second": b, "two": two}, open(H / "api.json", "w"), indent=1)
print(json.dumps(a["choices"][0], indent=1), a["usage"], b["usage"], b["choices"][0]["message"]["content"][:200], json.dumps(two["choices"][0]["message"], indent=1), sep="\n")
