"""run_agent.py: kite, the lesson's agent, on the 24 tasks, 8 trials each, through `claude -p` (the subscription's
command-line client; no API key). kite is Claude Haiku with the shop's policy as its system prompt, the nine shop tools
(kite_mcp.py) and no other tool.

Each trial is cached in agent_cache.jsonl (this folder), keyed by the sha256 of (model, policy, ticket, trial number),
so a rebuild never calls Claude and a stopped run resumes where it stopped. Every call attempt, cached or failed, is
counted in calls.jsonl against the lesson's budget of 400. At most 2 trials run at a time. Only the invented shop data
is sent.

  python3 run_agent.py plan            # what is cached, what is left
  python3 run_agent.py run [N]         # run up to N more trials (default: all)
"""
import hashlib, json, os, subprocess, sys, time, threading
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kite_world as W  # noqa: E402
from kite_tasks import TASKS, ticket  # noqa: E402

L10 = os.environ.get("EVAL_L10", os.path.expanduser("~/kb_data/evaluation/l10"))
RUN = os.path.join(L10, "run")                      # per-trial working folders: empty, so the client reads no project files
CACHE = os.path.join(HERE, "agent_cache.jsonl")
CALLS = os.path.join(HERE, "calls.jsonl")
MODEL = "haiku"
TRIALS = 8
BUDGET = 400
lock = threading.Lock()


def key_of(t, k):
    return hashlib.sha256(json.dumps([MODEL, W.POLICY, ticket(t), k]).encode()).hexdigest()[:24]


def load(path):
    return [json.loads(l) for l in open(path)] if os.path.exists(path) else []


def used():
    return len(load(CALLS))


def count_call(kind, key, ok, note=""):
    with lock, open(CALLS, "a") as f:
        f.write(json.dumps({"kind": kind, "key": key, "ok": ok, "note": note[:200], "t": round(time.time())}) + "\n")


def call(t, k):
    key = key_of(t, k)
    d = os.path.join(RUN, key)
    os.makedirs(d, exist_ok=True)
    logf = os.path.join(d, "calls.jsonl")
    if os.path.exists(logf):
        os.remove(logf)
    cfg = {"mcpServers": {"shop": {"command": sys.executable, "args": [os.path.join(HERE, "kite_mcp.py")],
                                   "env": {"KITE_LOG": logf}}}}
    cfgf = os.path.join(d, "mcp.json")
    json.dump(cfg, open(cfgf, "w"))
    cmd = ["claude", "-p", "--model", MODEL, "--setting-sources", "local", "--disable-slash-commands", "--tools", "", "--strict-mcp-config", "--mcp-config", cfgf,
           "--allowedTools", "mcp__shop__*", "--no-session-persistence", "--system-prompt", W.POLICY,
           "--output-format", "json", ticket(t)]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=600)
    dt = round(time.time() - t0, 1)
    try:
        out = json.loads(p.stdout)
    except json.JSONDecodeError:
        count_call("agent", key, False, (p.stdout + p.stderr)[-200:])
        raise RuntimeError("no JSON: " + (p.stdout + p.stderr)[-300:])
    if out.get("is_error"):
        count_call("agent", key, False, str(out.get("result"))[:200])
        raise RuntimeError("client error: " + str(out.get("result"))[:300])
    count_call("agent", key, True)
    calls = load(logf)
    usage = out.get("usage", {})
    rec = {"key": key, "task": t["id"], "trial": k, "reply": out.get("result", ""),
           "calls": [{"i": c["i"], "name": c["name"], "args": c["args"], "result": c["result"], "ok": c["ok"]} for c in calls],
           "final_state": calls[-1]["state"] if calls else W.state_key(W.START_DB),
           "num_turns": out.get("num_turns"), "cost_usd": out.get("total_cost_usd"), "seconds": dt,
           "api_ms": out.get("duration_api_ms"),
           "tokens": {k2: usage.get(k2) for k2 in ("input_tokens", "output_tokens", "cache_read_input_tokens",
                                                   "cache_creation_input_tokens")},
           "models": list((out.get("modelUsage") or {}).keys())}
    with lock, open(CACHE, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def main():
    done = {r["key"] for r in load(CACHE)}
    todo = [(t, k) for k in range(1, TRIALS + 1) for t in TASKS if key_of(t, k) not in done]
    print(f"{len(done)} cached, {len(todo)} to run, {used()} of {BUDGET} calls used", flush=True)
    if len(sys.argv) < 2 or sys.argv[1] != "run":
        return
    n = int(sys.argv[2]) if len(sys.argv) > 2 else len(todo)
    todo = todo[:n]
    if used() + len(todo) > BUDGET:
        sys.exit("over the lesson's call budget")

    def one(tk):
        t, k = tk
        if used() >= BUDGET:
            return
        try:
            r = call(t, k)
            print(t["id"], k, len(r["calls"]), "calls", r["seconds"], "s", r["cost_usd"], flush=True)
        except Exception as e:  # noqa: BLE001
            print("failed", t["id"], k, repr(e)[:300], flush=True)
            if "limit" in repr(e).lower():
                print("subscription limit reached: stopping", flush=True)
                os._exit(3)
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(one, todo))


if __name__ == "__main__":
    main()
