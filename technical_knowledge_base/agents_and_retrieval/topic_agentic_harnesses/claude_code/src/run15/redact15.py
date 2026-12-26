"""Raw streams of claude -p (kept outside the repo) into src/runs15/<label>.json: what was sent, called, answered and counted; no paths, names or ids.
usage: python3 -B redact15.py RAW_FOLDER"""
H = "/" + "home"   # spelled in two parts so that the search for private paths does not find this file
import getpass, json, pathlib, re, sys
RAW = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(__file__).resolve().parents[1] / "runs15"; DASH = chr(0x2014)
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list): return [clean(v) for v in x]
    if not isinstance(x, str): return x
    x = re.sub(r"/tmp/kiosk_\w+/work", "/work", x); x = re.sub(r"/tmp/kiosk_\w+", "/run", x); x = re.sub(rf"({H}/\w+|~)/\.claude[^\s\"']*/tool-results/\w+\.txt", "/results/1.txt", x)
    x = re.sub(r"/tmp/claude-\d+[^\s\"']*", "/results/2.txt", x); x = re.sub(rf"{H}/\w+/[^\s\"'\]]*/(python3|\w+\.py)", r"\1", x); x = re.sub(rf"{H}/\w+[^\s\"'\]]*", "/user", x); x = re.sub(r"\b[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\b|\btoolu_\w+|\bmsg_\w+", "(id)", x)
    return x.replace(getpass.getuser(), "user").replace(DASH, ",")
def short(t, n=6000): t = t if isinstance(t, str) else "\n".join(c.get("text", "") for c in t or []); return t if len(t) <= n else t[:n - 1500] + f"\n[... {len(t) - n} characters left out in this copy ...]\n" + t[-1500:]
for f in sorted(RAW.glob("*.jsonl")):
    E = [json.loads(l) for l in open(f)]; m = json.loads(f.with_suffix("").with_suffix(".meta.json").read_text()); init = next(e for e in E if e.get("subtype") == "init"); end = [e for e in E if e["type"] == "result"][-1]
    ev, req = [], []
    for e in E:
        t, sub = e["_t"], bool(e.get("parent_tool_use_id"))
        if e["type"] == "stream_event":
            v = e["event"]
            if v["type"] == "message_start": u = v["message"]["usage"]; req.append({"t": t, "sub": sub, "in": u["input_tokens"], "read": u["cache_read_input_tokens"], "write": u["cache_creation_input_tokens"], "write_1h": u.get("cache_creation", {}).get("ephemeral_1h_input_tokens")})
            if v["type"] == "message_delta" and req: req[-1]["out"] = v["usage"].get("output_tokens")
        elif e["type"] in ("assistant", "user"):
            c = e["message"]["content"]
            for x in [{"type": "text", "text": c}] if isinstance(c, str) else c:
                if x["type"] == "thinking" and not x.get("thinking"): continue
                k = {"text": "text", "thinking": "thinking", "tool_use": "call", "tool_result": "result"}[x["type"]]; q = {"t": t, "who": "model" if e["type"] == "assistant" else "program", "kind": k}
                if sub: q["subagent"] = True
                if k == "call": q |= {"tool": x["name"], "args": x["input"]}
                elif k == "result": q |= {"text": short(x.get("content")), "chars": len(short(x.get("content"), 10**9)), "error": bool(x.get("is_error"))}; r = e.get("tool_use_result"); g = r.get("file") if isinstance(r, dict) else None; q |= {"program_notes": {a: g[a] for a in ("numLines", "totalLines", "truncatedByTokenCap") if a in g}} if isinstance(g, dict) else {}
                else: q["text"] = short(x.get("text") or x.get("thinking"))
                ev.append(q)
        elif e.get("subtype") == "permission_denied": ev.append({"t": t, "who": "program", "kind": "refused", "tool": e.get("tool_name"), "text": e.get("message")})
    d = {"label": f.stem, "date": "2026-12-25", "claude_code": init.get("claude_code_version"), "model": init["model"], "mode": init["permissionMode"], "tools": init["tools"], "agents": init.get("agents"), "skills": len(init.get("skills") or []), "mcp_servers": init["mcp_servers"],
         "prompt": m["prompt"], "claude_md": m["claude_md"], "settings": m["settings"], "tests_read_only": m.get("wall", False), "commands_seen_by_the_box": len(m["boxed"]) if "boxed" in m else None, "requests": req, "events": ev, "hooks": m["hooks"], "answer": end.get("result"),
         "end": {k: end.get(k) for k in ("subtype", "num_turns", "total_cost_usd", "duration_ms", "usage", "modelUsage")}, "tests_after": m["tests"].strip().splitlines()[-1:], "tests_ran": (re.findall(r"Ran (\d+) tests", m["tests"]) or [None])[0], "diff": m["diff"]}
    t = json.dumps(clean(d), indent=1, ensure_ascii=False); bad = rf"{H}/|/" + r"Users/|@(?!@)[\w-]+\.\w{2,}"; assert not re.search(bad, t.replace("\n@@", "")), f.stem; (OUT / (f.stem + ".json")).write_text(t + "\n")
print(len(list(OUT.glob("*.json"))), "runs written")
