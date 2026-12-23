"""kite_mcp.py: the shop's nine tools as a stdio MCP server (JSON-RPC 2.0, one message per line), for one trial.

Started by `claude -p` through --mcp-config. Every tool call is applied to a fresh copy of the start database and
logged, with its arguments, result and time, to the file named by KITE_LOG (one JSON line per call). The 16th call is
refused (the step budget). The server knows nothing about the task; it only keeps the world and the log.
"""
import copy, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kite_world as W  # noqa: E402

LOG = os.environ.get("KITE_LOG")
db = copy.deepcopy(W.START_DB)
n_calls = 0


def send(msg):
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def log(rec):
    if LOG:
        with open(LOG, "a") as f:
            f.write(json.dumps(rec) + "\n")


for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        req = json.loads(line)
    except json.JSONDecodeError:
        continue
    mid, method = req.get("id"), req.get("method")
    if method == "initialize":
        pv = (req.get("params") or {}).get("protocolVersion", "2025-06-18")
        send({"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": pv, "capabilities": {"tools": {}},
                                                       "serverInfo": {"name": "shop", "version": "1.0"}}})
    elif method == "tools/list":
        send({"jsonrpc": "2.0", "id": mid, "result": {"tools": W.mcp_tools()}})
    elif method == "tools/call":
        p = req.get("params") or {}
        name, args = p.get("name"), p.get("arguments") or {}
        n_calls += 1
        if n_calls > W.MAX_CALLS:
            res, ok = {"error": "step budget exhausted: no more tool calls are allowed in this ticket"}, False
        else:
            res, ok = W.apply(db, name, args)
        log({"i": n_calls, "t": round(time.time(), 3), "name": name, "args": args, "result": res, "ok": ok,
             "state": W.state_key(db)})
        send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": json.dumps(res)}],
                                                       "isError": not ok}})
    elif method == "ping":
        send({"jsonrpc": "2.0", "id": mid, "result": {}})
    elif mid is not None:
        send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}})
