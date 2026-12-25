"""finch's four tools for another agent: a small MCP server over standard input and output. Every call still acts inside the sandbox (finch.act).
usage: python3 -B hands_server.py <throwaway copy of the project>"""
import json, sys
import finch
PROJECT, S = sys.argv[1], finch.Settings(tools=tuple(finch.TOOLS))
for line in sys.stdin:
    q = json.loads(line)
    if "id" not in q: continue
    m = q["method"]
    if m == "initialize": r = {"protocolVersion": q["params"]["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "finch", "version": "1"}}
    elif m == "tools/list": r = {"tools": [{"name": n, "description": t["function"]["description"], "inputSchema": t["function"]["parameters"]} for n, t in finch.TOOLS.items()]}
    elif m == "tools/call": r = {"content": [{"type": "text", "text": finch.act(q["params"]["name"], q["params"].get("arguments", {}), PROJECT, S)["result"]}]}
    elif m == "ping": r = {}
    else: print(json.dumps({"jsonrpc": "2.0", "id": q["id"], "error": {"code": -32601, "message": "not here"}}), flush=True); continue
    print(json.dumps({"jsonrpc": "2.0", "id": q["id"], "result": r}), flush=True)
