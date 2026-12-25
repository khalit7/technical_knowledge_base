"""A strong model on the same project: claude -p with finch's own four tools and no others, so nothing it does leaves the sandbox. One run a task, cached.

usage: python3 -B claude_run.py [task ...]     Default: the tiny task and twelve test tasks, two of each kind, the hardest first, chosen by this rule and not by result.
Claude Code's own tools, settings, memory, added plugins and servers are switched off; the first event of each run is checked for that (plugins that are part of Claude Code itself, path "builtin", remain).
Raw answers stay in ~/kb_data/agents/world/claude/; cleaned records (no ids, paths or account data) go to out/claude/."""
import fcntl, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
import build_tasks as B, finch, runner, sandbox as S
HERE = pathlib.Path(__file__).resolve().parent; RAW = pathlib.Path.home() / "kb_data/agents/world/claude"; OUT = HERE / "out/claude"; MODEL = "claude-sonnet-5-5"; MOST = 60
tasks = [t for t in json.loads((HERE / "out/tasks.json").read_text()) if t["set"] == "test"]; pick = ["five-cents"]
for k in dict.fromkeys(t["kind"] for t in tasks): pick += [t["name"] for t in sorted((t for t in tasks if t["kind"] == k), key=lambda t: -t["level"])][:2]
RAW.mkdir(exist_ok=True); OUT.mkdir(parents=True, exist_ok=True); ALLOWED = [f"mcp__finch__{n}" for n in finch.TOOLS]
def clean(events, row):
    out = [{"kind": "start", "model": row["model"], "system": finch.SYSTEM, "tools": list(finch.TOOLS), "text": row["text"]}]; names = {}
    for e in events:
        if e["type"] not in ("assistant", "user") or not isinstance(e["message"]["content"], list): continue
        for c in e["message"]["content"]:
            if c["type"] == "text" and e["type"] == "assistant": out.append({"kind": "text", "text": c["text"]})
            if c["type"] == "tool_use": names[c["id"]] = c["name"].replace("mcp__finch__", ""); out.append({"kind": "call", "name": names[c["id"]], "args": c["input"]})
            if c["type"] == "tool_result": x = c["content"]; out.append({"kind": "result", "name": names.get(c["tool_use_id"]), "text": x if isinstance(x, str) else "".join(y.get("text", "") for y in x)})
    text = json.dumps(out + [{"kind": "end", **{k: v for k, v in row.items() if k != "text"}}]).replace("\\u2014", ", ")
    if re.search(r"/home/|khalid|session_id|sk-ant|[\w.]+@[\w-]+\.\w", text, re.I): raise SystemExit("something private is left in the record of " + row["task"])
    return json.loads(text)
def one(t):
    raw = RAW / f"{t['name']}.json"
    if not raw.exists():
        if len(list(RAW.glob("*.call"))) >= MOST: raise SystemExit("the budget of calls is used up")
        (RAW / f"{t['name']}_{int(time.time())}.call").touch()
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_claude_")); project = S.copy_project(B.OUT / t["name"] / "start", tmp); empty = tmp / "empty"; empty.mkdir()
        (tmp / "servers.json").write_text(json.dumps({"mcpServers": {"finch": {"command": sys.executable, "args": ["-B", str(HERE / "hands_server.py"), str(project)]}}}))
        env = {k: os.environ[k] for k in ("HOME", "PATH", "LANG", "CLAUDE_CONFIG_DIR", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS") if k in os.environ}; env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
        start = time.time(); p = subprocess.run(["claude", "-p", t["text"], "--model", MODEL, "--output-format", "stream-json", "--verbose", "--no-session-persistence", "--setting-sources", "", "--strict-mcp-config", "--mcp-config", str(tmp / "servers.json"),
            "--restricted", "--disable-slash-commands", "--tools", "", "--allowedTools", ",".join(ALLOWED), "--system-prompt", finch.SYSTEM], cwd=empty, env=env, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL)
        events = [json.loads(x) for x in p.stdout.splitlines() if x.startswith("{")]; first = next((e for e in events if e.get("subtype") == "init"), None)
        if not first: raise SystemExit("no first event: " + p.stdout[-300:] + p.stderr[-300:])
        if sorted(first["tools"]) != sorted(ALLOWED) or [s["name"] for s in first["mcp_servers"]] != ["finch"] or any(x.get("path") != "builtin" for x in first.get("plugins") or []) or first.get("skills") or first.get("memory_paths"): raise SystemExit("something of this machine was loaded: " + json.dumps({k: first.get(k) for k in ("tools", "mcp_servers", "plugins", "skills", "memory_paths")}))
        score = B.hidden(project, t["name"]); diff = runner.changes(B.OUT / t["name"] / "start", project)
        raw.write_text(json.dumps({"events": events, "score": {k: score[k] for k in ("passed", "hidden", "old")}, "changed": diff, "seconds": round(time.time() - start, 1), "loaded": {k: first.get(k) for k in ("tools", "mcp_servers", "plugins", "skills", "agents", "model", "claude_code_version")}})); shutil.rmtree(tmp)
    d = json.loads(raw.read_text()); end = next(e for e in d["events"] if e["type"] == "result"); u = end["usage"]; calls = sum(c["type"] == "tool_use" for e in d["events"] if e["type"] == "assistant" for c in e["message"]["content"])
    row = dict(task=t["name"], text=t["text"], model=d["loaded"]["model"], claude_code=d["loaded"]["claude_code_version"], passed=d["score"]["passed"], why=end["subtype"], calls=calls, tokens_in=u["input_tokens"] + u["cache_read_input_tokens"] + u["cache_creation_input_tokens"], tokens_cached=u["cache_read_input_tokens"], tokens_out=u["output_tokens"], seconds=d["seconds"], touched_tests=any(f.startswith("tests/") for f in d["changed"]), changed=d["changed"])
    (OUT / f"{t['name']}.json").write_text(json.dumps(clean(d["events"], row), indent=1)); return {k: v for k, v in row.items() if k not in ("text", "changed")}
if __name__ == "__main__":
    kept = B.hold(fcntl.LOCK_SH)
    want = sys.argv[1:] or pick; rows = []
    for n in want: r = one(next(t for t in tasks if t["name"] == n)); rows.append(r); print(r, flush=True)
    if not sys.argv[1:]: json.dump({"chosen": pick, "calls made": len(list(RAW.glob("*.call"))), "runs": rows}, open(HERE / "out/claude.json", "w"), indent=1); print(sum(r["passed"] for r in rows), "of", len(rows), "passed")
