"""Tokens of the tool descriptions, counted by the server (one prompt for each set, nothing generated beyond one token). Writes sizes.json."""
import copy, json, sys, urllib.request, tools3, finch
def n(tools):
    b = {"model": "small", "messages": [{"role": "system", "content": finch.SYSTEM}, {"role": "user", "content": "format_money(5) in kiosk/money.py returns '0.5'. Five cents should be '0.05'. Please fix it."}], "max_tokens": 1, "chat_template_kwargs": {"enable_thinking": False}, **({"tools": tools, "tool_choice": "none"} if tools else {})}
    return json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8019/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"})))["usage"]["prompt_tokens"]
T = {k: v for k, v in finch.TOOLS.items()}; plain = [T[t] for t in tools3.PLAIN]; full = tools3.FULL; other = [tools3.tool(f"tool_{i:02d}", full[i % 3]["function"]["description"], path="Path of the file from the project folder, for example kiosk/money.py") for i in range(20)]
out = {"no tools": n([]), **{f"only {t}": n([T[t]]) for t in tools3.PLAIN}, "plain three": n(plain), "plus list_files": n(plain + [tools3.LIST_FILES]), "plus list_directory": n(plain + [tools3.LIST_DIRECTORY]), "plus write_file": n(plain + [T["write_file"]]), "part": n([tools3.READ_PART] + plain[1:]), "bare": n([tools3.bare(t) for t in plain]), "full": n(full), "full, and 20 made-up tools": n(full + other)}
json.dump(out, open(tools3.HERE / "sizes.json", "w"), indent=1); print(out)
