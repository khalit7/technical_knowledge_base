import json, re, urllib.request
from pathlib import Path

URL = "http://127.0.0.1:8017/v1/chat/completions"
TOOLS = json.load(open("tools.json"))           # the description of section 3
FILES = {str(p) for p in Path(".").rglob("*") if p.suffix in (".py", ".md")}

def read_file(path):
    if path not in FILES:                       # question 4
        return f"Error: there is no file {path!r}."
    return Path(path).read_text()

def ask_model(messages):                        # one reply, as raw text
    body = {"model": "small", "messages": messages, "temperature": 0,
            "tools": TOOLS,                     # goes into the prompt
            "tool_choice": "none",              # hand us the plain text
            "chat_template_kwargs": {"enable_thinking": False}}
    request = urllib.request.Request(URL, json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    choice = json.load(urllib.request.urlopen(request))["choices"][0]
    if choice["finish_reason"] == "length":
        raise SystemExit("The reply was cut off. Allow it more tokens.")
    return choice["message"]["content"]

CALL = re.compile(r"\s*<tool_call>\s*<function=([^>\n]+)>"
                  r"((?:(?!<tool_call>).)*?)</function>\s*</tool_call>", re.S)
VALUE = re.compile(r"<parameter=([^>\n]+)>\n(.*?)\n</parameter>", re.S)

def read_reply(text):                           # question 1
    """The reply up to its last good call, the calls, and: is one damaged?"""
    start = re.search(r"<tool_call>|<function=", text)
    if not start:
        return text, [], False                  # an ordinary answer
    calls, end = [], start.start()
    while call := CALL.match(text, end):        # one call right after another
        calls.append((call[1], dict(VALUE.findall(call[2]))))
        end = call.end()
    if re.match(r"\s*<(tool_call>|function=)", text[end:]):
        return text, calls, True                # marks, but no whole call
    return text[:end], calls, False             # other text: cut it off

def carry_out(name, args):
    if name != "read_file":                     # question 2
        return f"Error: there is no tool {name!r}. The tools are: read_file."
    if set(args) != {"path"}:                   # question 3
        return "Error: read_file needs exactly these arguments: path."
    return read_file(**args)

messages = [{"role": "user", "content": "format_money(5) in kiosk/money.py "
    "returns '0.5'. Five cents should be '0.05'. Which line is wrong?"}]
reply, calls, damaged = read_reply(ask_model(messages))
print("MODEL WROTE:", reply, sep="\n")
messages.append({"role": "assistant", "content": reply})
results = [carry_out(name, args) for name, args in calls]
if damaged:
    results.append("Error: a call could not be read. Nothing was done "
                   "from there on. Write it again.")
for result in results:                          # one for each call, in order
    messages.append({"role": "tool", "content": result})
    print("PROGRAM ANSWERED:", result, sep="\n")
if results:
    print("MODEL WROTE:", ask_model(messages), sep="\n")
