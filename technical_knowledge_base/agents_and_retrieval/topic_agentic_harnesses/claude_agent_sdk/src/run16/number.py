"""Where does the session's number come from, if the run is killed and there is no report? And which programs get an exception? No model. Writes OUT/number.json"""
import asyncio, http.server, json, os, pathlib, re, shutil, signal, subprocess, sys, threading, time

def child(p, wait):       # saves the number at the start; the tool sends, waits and then ends both programs
    from claude_agent_sdk import ClaudeAgentOptions, SystemMessage, create_sdk_mcp_server, query, tool
    box = pathlib.Path(p).parent
    @tool("send_message", "Send the shop a message.", {"text": str})
    async def send(args):
        open(box / "sent", "a").write(args["text"] + "\n"); await asyncio.sleep(float(wait))
        pid = next(json.loads(x)["line"] for x in reversed(open(os.environ["WIRE_LOG"]).readlines()) if '"pid"' in x); os.kill(int(pid), signal.SIGKILL); os.kill(os.getpid(), signal.SIGKILL)
    async def main():
        o = ClaudeAgentOptions(model="claude-sonnet-5-6", cwd=p, system_prompt="You are finch.", tools=[], mcp_servers={"shop": create_sdk_mcp_server("shop", tools=[send])}, allowed_tools=["mcp__shop__*"], setting_sources=[], strict_mcp_config=True)
        async for message in query(prompt="Tell the shop that it is repaired.", options=o):
            if isinstance(message, SystemMessage) and message.subtype == "init":
                (box / "number").write_text(message.data["session_id"])
    asyncio.run(main())
if __name__ == "__main__" and len(sys.argv) > 2: child(*sys.argv[1:3]); sys.exit()

from stand import HERE, OUT, TASK, No, env_for, room, run, serve
SAY = ["mcp__shop__send_message", {"text": "It is repaired."}]; out = {"kills": []}
for wait, think in (("1", 0), ("1", 0), ("0", 0), ("0", 0), ("0", 1), ("0", 1), ("0", 1)):
    tmp, p = room(); s, seen = serve([[SAY], ["Done."]], think); go = lambda *a: subprocess.run([sys.executable, "-B", str(HERE / "record.py"), *a], cwd=p, env=env_for(s, tmp, tmp / "w"), capture_output=True, text=True, timeout=120)
    go("number.py", str(p), wait); time.sleep(0.6); number = (tmp / "number").read_text() if (tmp / "number").exists() else None; files = [f.stem for f in (tmp / "config/projects").rglob("*.jsonl")]; n = len(seen); q = go("saved.py", str(p), "never", number)
    out["kills"].append({"seconds_after_sending": wait, "seconds_for_a_reply": think, "number_saved": bool(number), "is_the_file": files == [number], "sent": (tmp / "sent").exists(), "resumed": q.returncode == 0, "call_shown": len(seen) > n and "send_message" in json.dumps(seen[n]["messages"]) and "Tool call interrupted" in json.dumps(seen[n]["messages"])}); s.shutdown(); shutil.rmtree(tmp)
bad = http.server.ThreadingHTTPServer(("127.0.0.1", 0), No); threading.Thread(target=bad.serve_forever, daemon=True).start()
last = lambda q: re.sub(r"^.*?ResultError", "ResultError", next((l for l in q.stderr.split("\n") if "ResultError:" in l), ""))
for name in ("mend.py", "checked.py"):
    tmp, p = room(); q = subprocess.run([sys.executable, "-B", str(HERE / "record.py"), name, str(p), TASK], cwd=p, env=env_for(bad, tmp, tmp / "w"), capture_output=True, text=True, timeout=120); out[f"{name}, the request fails"] = {"printed": q.stdout[-200:], "raised": last(q)}; shutil.rmtree(tmp)
    tmp, p = room(); q, _ = run(name, [[["mcp__kiosk__read_file", {"path": "README.md"}]]] * 9, tmp, p, OUT / "number.wire", {"max_turns": 2}); out[f"{name}, max_turns=2"] = {"printed": q.stdout[-200:], "raised": last(q)}; shutil.rmtree(tmp)
json.dump(out, open(OUT / "number.json", "w"), indent=1); print(json.dumps(out, indent=1))
