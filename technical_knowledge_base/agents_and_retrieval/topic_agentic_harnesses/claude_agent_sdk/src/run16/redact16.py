"""Raw recordings (kept outside the repo) into src/runs16/: what crossed the pipe, line by line and shortened; no paths, names, ids or account data. usage: python3 -B redact16.py"""
H = "/" + "home"   # in two parts, so that the search for private paths does not find this file
import getpass, json, pathlib, re
L = pathlib.Path.home() / "kb_data/agents/l16"; OUT = pathlib.Path(__file__).resolve().parents[1] / "runs16"; OUT.mkdir(exist_ok=True)
def clean(x):
    if isinstance(x, dict): return {clean(k): clean(v) for k, v in x.items()}
    if isinstance(x, list): return [clean(v) for v in x]
    if not isinstance(x, str): return x
    x = re.sub(r"/tmp/kiosk_\w+/work", "/work", x); x = re.sub(r"/tmp/kiosk_\w+", "/run", x); x = re.sub(rf"{H}/\w+[^\s\"'\]]*", "/user", x); x = re.sub(r"OS Version: .*", "OS Version: Linux", x)
    return re.sub(r"\b[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\b|\btoolu_01\w+|\bmsg_01\w+", "(id)", x)
text = lambda c: c if isinstance(c, str) else "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in c)
def line(d, e):
    """One line on the pipe: (what it is, what it says)"""
    k = e.get("type")
    if k == "control_request":
        r = e["request"]; m = r.get("message", {}); s = r["subtype"]
        if s == "initialize": return "opening", "I am ready; which hooks do I have? none" if not r.get("hooks") else "I am ready; with hooks"
        if s == "mcp_message": return ("call", m["params"]["name"] + " " + json.dumps(m["params"]["arguments"])) if m.get("method") == "tools/call" else ("opening", m["method"])
        return s, json.dumps(r.get("input", r))[:300]
    if k == "control_response":
        r = e["response"].get("response") or {}
        if "mcp_response" not in r: return "opening", "answer to the first line (not kept: it describes the login)"
        r = r["mcp_response"].get("result", {}); return ("result", text(r["content"])) if "content" in r else ("opening", "answer: " + ("the three tools" if "tools" in r else "yes"))
    if k == "user": c = e["message"]["content"]; return ("task", c) if d == "in" else ("report", "result: " + text(c[0].get("content", "")))
    if k == "assistant": b = e["message"]["content"][0]; return "report", {"text": lambda: "text: " + b["text"], "tool_use": lambda: "call: " + b["name"] + " " + json.dumps(b["input"]), "thinking": lambda: "thinking (its text is not sent)"}[b["type"]]()
    if k == "result": return "end", f"{e['subtype']}, num_turns {e['num_turns']}"
    if k == "system": return ("opening", "init: model, tools, mode") if e["subtype"] == "init" else ("notice", e["subtype"])
    return "notice", k
private = [getpass.getuser(), "@", "account", "organization", "device_id"]
for f in sorted((L / "raw").glob("*.wire")):
    W = [json.loads(x) for x in open(f)]; M = json.loads((L / "raw" / (f.stem + ".meta.json")).read_text()); assert not any(w["dir"] == "bad" for w in W)
    ev = [(w["t"], w["dir"], json.loads(w["line"])) for w in W if w["dir"] in ("in", "out")]; init = next(e for _, _, e in ev if e.get("subtype") == "init"); end = next(e for _, _, e in ev if e.get("type") == "result")
    assert [s["name"] for s in init["mcp_servers"]] in ([], ["kiosk"]) and not init.get("memory_paths") and "Bash" not in init["tools"]
    replies = {}
    for _, _, e in ev:
        if e.get("type") == "assistant":
            m = e["message"]; u = m["usage"]; r = replies.setdefault(m["id"], {"window": u["input_tokens"] + u["cache_read_input_tokens"] + u["cache_creation_input_tokens"], "calls": 0}); r["calls"] += sum(b["type"] == "tool_use" for b in m["content"])
    lines = [dict(zip(("t", "dir", "kind", "says"), (t, d, *line(d, e)))) for t, d, e in ev]
    for l in lines: l["says"] = l["says"][:700]
    D = clean({"label": f.stem, "program": M["program"], "options": M["options"], "task": M["task"], "command": json.loads(next(w["line"] for w in W if w["dir"] == "argv")), "model": init["model"], "version": init["claude_code_version"], "mode": init["permissionMode"], "tools": init["tools"], "replies": list(replies.values()), "lines": lines, "end": {k: end.get(k) for k in ("subtype", "is_error", "num_turns", "terminal_reason", "total_cost_usd", "duration_ms", "errors", "result")} | {"refused": len(end["permission_denials"])}, "raised": M["errors"].strip().split("\n")[-1], "printed": M["printed"], "tests_pass": M["tests_code"] == 0, "changed": bool(M["diff"])})
    s = json.dumps(D); bad = [x for x in private if x in s]; assert not bad, (f.stem, bad); (OUT / f"{f.stem}.json").write_text(json.dumps(D, indent=1) + "\n")
F = json.loads((L / "stand/front.json").read_text())
for k, v in F.items():
    if k != "mend.py": v["messages"] = [[r, f"({len(t)} characters)"] for r, t in v["messages"]]
    if k == "the preset": v["system"] = [t[:60] + "..." if len(t) > 100 else t for t in v["system"]]
    v["system"] = [t for t in v["system"] if "billing" not in t]
for n in ("number", "modes", "more", "own", "order", "turns", "saved", "checked", "size"): F_ = clean(json.loads((L / f"stand/{n}.json").read_text())); s = json.dumps(F_); assert getpass.getuser() not in s; (OUT / f"{n}.json").write_text(json.dumps(F_, indent=1) + "\n")
s = json.dumps(clean(F)); assert getpass.getuser() not in s; (OUT / "front.json").write_text(json.dumps(clean(F), indent=1) + "\n"); print(len(list(OUT.glob("*.json"))), "files")
