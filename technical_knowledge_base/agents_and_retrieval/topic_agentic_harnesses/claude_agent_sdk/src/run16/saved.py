"""Is a reply on the disk before its call is carried out? A stand-in for the model; our own tool sends a "message" (a line in a file) and is stopped at a chosen moment. Then the session is resumed. Writes OUT/saved.json"""
import asyncio, json, os, pathlib, shutil, signal, subprocess, sys, time

def child(p, moment, session):       # the program that uses the SDK; killed together with its claude at the moment asked for
    from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, create_sdk_mcp_server, query, tool
    box = pathlib.Path(p).parent; disk = lambda: [json.loads(x) for f in (box / "config/projects").rglob("*.jsonl") for x in open(f)]
    noted = lambda: [e["name"].split("__")[-1] for e in disk() if e.get("type") == "call-started"]      # the short note "this call begins now"
    kinds = lambda: [b["type"] for e in disk() if e.get("type") in ("assistant", "user") and isinstance(e["message"]["content"], list) for b in e["message"]["content"]]
    def die():
        (box / "at-death.json").write_text(json.dumps([noted(), kinds()])); pid = next(json.loads(x)["line"] for x in reversed(open(os.environ["WIRE_LOG"]).readlines()) if '"pid"' in x)
        os.kill(int(pid), signal.SIGKILL); os.kill(os.getpid(), signal.SIGKILL)
    moment, _, wait = moment.partition("-")      # "before-1": the tool waits one second first, then the end comes before it has done anything
    @tool("send_message", "Send the shop a message.", {"text": str})
    async def send(args):
        t0, first, note = time.time(), None, "send_message" in noted()
        if moment == "watch":                    # how long until the reply with this call is on the disk?
            while time.time() - t0 < 5 and first is None:
                if kinds().count("tool_use") == 2: first = round((time.time() - t0) * 1000)
                await asyncio.sleep(0.002)
            (box / "first.json").write_text(json.dumps([note, first]))
        if wait: await asyncio.sleep(float(wait))
        if moment == "before": die()
        with open(box / "sent", "a") as f: f.write(args["text"] + "\n")
        (box / "seen.json").write_text(json.dumps([noted(), kinds()]))
        if moment == "after": die()
        return {"content": [{"type": "text", "text": "Sent."}]}
    @tool("opening_hours", "When is the shop open?", {})
    async def hours(args): return {"content": [{"type": "text", "text": "8:00 to 18:00"}]}
    async def main():
        o = ClaudeAgentOptions(model="claude-sonnet-5-6", cwd=p, system_prompt="You are finch.", tools=[], mcp_servers={"shop": create_sdk_mcp_server("shop", tools=[hours, send])}, allowed_tools=["mcp__shop__*"], setting_sources=[], strict_mcp_config=True, **({"resume": session} if session else {}))
        async for m in query(prompt="Go on." if session else "Look up the opening hours, then tell the shop that it is repaired.", options=o):
            if isinstance(m, ResultMessage): print(json.dumps({"subtype": m.subtype, "session": m.session_id, "is_error": m.is_error}))
    asyncio.run(main())

if __name__ == "__main__" and len(sys.argv) > 2: child(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ""); sys.exit()

from stand import OUT, env_for, room, serve
HERE = pathlib.Path(__file__).resolve().parent; LOOK, SAY = ["mcp__shop__opening_hours", {}], ["mcp__shop__send_message", {"text": "It is repaired."}]
def script(q):      # the stand-in: looks up first, sends once, and is done as soon as its list holds the sending
    used = [b["name"] for m in q["messages"] if isinstance(m["content"], list) for b in m["content"] if b.get("type") == "tool_use"]
    return [LOOK] if LOOK[0] not in used else [SAY] if SAY[0] not in used else ["Done."]
def short(m):
    c = m["content"]; return [m["role"], [{"type": "text", "text": c}] if isinstance(c, str) else [{k: v for k, v in b.items() if k in ("type", "text", "name", "input", "content", "is_error")} for b in c]]
out = {}
for moment in ["watch"] * 20 + ["before", "before-1", "after", "after-1"]:
    tmp, p = room(); s, seen = serve(script, think=1); wire = OUT / f"saved_{moment}.wire"; wire.unlink(missing_ok=True)
    go = lambda *a: subprocess.run([sys.executable, "-B", str(HERE / "record.py"), "saved.py", str(p), *a], cwd=p, env=env_for(s, tmp, wire), capture_output=True, text=True, timeout=120)
    q = go(moment); r = {"exit": q.returncode, "printed": q.stdout, "errors": q.stderr[-600:], "saved_while_the_tool_ran": json.loads((tmp / "seen.json").read_text()) if (tmp / "seen.json").exists() else None, "saved_when_killed": json.loads((tmp / "at-death.json").read_text()) if (tmp / "at-death.json").exists() else None}
    time.sleep(1); files = list((tmp / "config/projects").rglob("*.jsonl")); r["session_files"] = len(files)
    if moment != "watch":
        n = len(seen); q = go("never", files[0].stem); r["second"] = {"exit": q.returncode, "printed": q.stdout, "errors": q.stderr[-600:], "first_request": [short(m) for m in seen[n]["messages"]] if len(seen) > n else None, "requests": len(seen) - n}
    r["messages_sent"] = (tmp / "sent").read_text().count("\n") if (tmp / "sent").exists() else 0
    s.shutdown()
    if moment == "watch": out.setdefault("watch: note there at once, reply after ms", []).append(json.loads((tmp / "first.json").read_text()))
    else: out[moment] = r
    shutil.rmtree(tmp)
json.dump(out, open(OUT / "saved.json", "w"), indent=1); print(json.dumps(out, indent=1))
