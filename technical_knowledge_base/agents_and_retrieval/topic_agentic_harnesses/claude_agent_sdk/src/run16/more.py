"""Three more tests without a model. A: limits when one child gets several questions. B: a request that fails. C: the run is killed very early. Writes OUT/more.json"""
import asyncio, http.server, json, os, shutil, subprocess, sys, threading, time

async def rounds(p, n):
    from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, ResultMessage
    from kiosk_tools import kiosk
    async with ClaudeSDKClient(options=ClaudeAgentOptions(model="claude-sonnet-5-6", cwd=p, tools=[], mcp_servers={"kiosk": kiosk}, allowed_tools=["mcp__kiosk__*"], setting_sources=[], strict_mcp_config=True)) as a:
        for i in range(n):
            await a.query(f"question {i}")
            async for m in a.receive_response():
                if isinstance(m, ResultMessage): print(json.dumps([m.subtype, m.is_error, round(m.total_cost_usd, 4), (m.result or "")[:80]]))
if __name__ == "__main__" and len(sys.argv) > 2: asyncio.run(rounds(sys.argv[1], int(sys.argv[2]))); sys.exit()

from stand import HERE, OUT, No, env_for, room, serve
READ = ["mcp__kiosk__read_file", {"path": "README.md"}]; SAY = ["mcp__shop__send_message", {"text": "It is repaired."}]; out = {}
def ask(server, tmp, p, n, options={}): q = subprocess.run([sys.executable, "-B", str(HERE / "record.py"), "more.py", str(p), str(n)], cwd=p, env=env_for(server, tmp, tmp / "w", OPTIONS=json.dumps(options)), capture_output=True, text=True, timeout=120); return [json.loads(l) for l in q.stdout.split("\n") if l.startswith("[")]
def two(q):       # in each round one call, then a text
    u = [m for m in q["messages"] if m["role"] == "user"][-1]["content"]; return ["Done."] if isinstance(u, list) and any(b.get("type") == "tool_result" for b in u) else [READ]
for name, o in (("max_turns=2, three questions of two replies each", {"max_turns": 2}), ("max_budget_usd=0.01, three questions", {"max_budget_usd": 0.01})):
    tmp, p = room(); s, seen = serve(two); r = ask(s, tmp, p, 3, o); s.shutdown(); shutil.rmtree(tmp); out[name] = {"ends": r, "requests": len(seen)}
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), No); threading.Thread(target=s.serve_forever, daemon=True).start(); tmp, p = room(); out["the request fails (400)"] = {"ends": ask(s, tmp, p, 1)}; s.shutdown(); shutil.rmtree(tmp)
early = []
for i in range(5):
    tmp, p = room(); s, seen = serve([[SAY], ["Done."]]); f = lambda *a: subprocess.run([sys.executable, "-B", str(HERE / "record.py"), "saved.py", str(p), *a], cwd=p, env=env_for(s, tmp, tmp / "w"), capture_output=True, text=True, timeout=120)
    f("after"); time.sleep(0.6); files = list((tmp / "config/projects").rglob("*.jsonl")); kinds = [json.loads(l)["type"] for x in files for l in open(x)]; q = f("never", files[0].stem) if files else None
    early.append({"sent": (tmp / "sent").exists(), "in_the_file": kinds, "resume": q and [q.returncode, "No conversation found" in q.stdout + q.stderr]}); s.shutdown(); shutil.rmtree(tmp)
out["killed right after the first call, model answers at once"] = early
json.dump(out, open(OUT / "more.json", "w"), indent=1); print(json.dumps(out, indent=1))
