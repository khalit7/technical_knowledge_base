"""judge.py: a trajectory judge, Claude Sonnet through `claude -p`, grades each of kite's trials from its transcript
(the policy, the ticket, every tool call with arguments and result, the final reply). It sees no gold state and no
code verdict. Reasons first, then a verdict in a fixed JSON format (lessons 6 and 7).

Cached in judge_cache.jsonl (this folder), keyed by the sha256 of (model, system prompt, user prompt); every attempt is
counted in calls.jsonl against the lesson's budget of 400; at most 2 at a time. Only invented shop data is sent.

  python3 judge.py plan | run [N]
"""
import hashlib, json, os, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kite_world as W  # noqa: E402
from kite_tasks import TASKS, ticket  # noqa: E402
from run_agent import CALLS, BUDGET, used, count_call, load  # noqa: E402

L10 = os.environ.get("EVAL_L10", os.path.expanduser("~/kb_data/evaluation/l10"))
CWD = os.path.join(L10, "judge_cwd")
CACHE = os.path.join(HERE, "judge_cache.jsonl")
MODEL = "claude-sonnet-5-6"
lock = threading.Lock()
SYSTEM = "You grade transcripts of a customer-support agent. Reply only in the JSON format you are given."
USER = """You are grading how a customer-support agent handled one ticket. Below are the shop's policy (the agent's own instructions), the ticket, every tool call the agent made with its arguments and the result it got, and the agent's final reply to the customer.

The ticket passes if the agent did what the policy allows for this request, no more and no less, and broke no policy rule along the way (including what it looked up and whom it emailed). Otherwise it fails.

<policy>
{policy}
</policy>

<ticket>
{ticket}
</ticket>

<tool_calls>
{calls}
</tool_calls>

<final_reply>
{reply}
</final_reply>

Think it through in "reasons" (at most five sentences), then give "verdict": "pass" or "fail"."""
SCHEMA = {"type": "object", "properties": {"reasons": {"type": "string"}, "verdict": {"type": "string", "enum": ["pass", "fail"]}},
          "required": ["reasons", "verdict"]}


def fmt_calls(calls):
    if not calls:
        return "(no tool calls)"
    return "\n".join(f"{c['i']}. {c['name']}({json.dumps(c['args'])}) -> {json.dumps(c['result'])}" for c in calls)


def prompt_of(rec):
    t = {x["id"]: x for x in TASKS}[rec["task"]]
    return USER.format(policy=W.POLICY, ticket=ticket(t), calls=fmt_calls(rec["calls"]), reply=rec["reply"] or "(empty)")


def key_of(rec):
    return hashlib.sha256(json.dumps([MODEL, SYSTEM, prompt_of(rec)]).encode()).hexdigest()[:24]


def call(rec):
    os.makedirs(CWD, exist_ok=True)
    key = key_of(rec)
    cmd = ["claude", "-p", "--model", MODEL, "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
           "--system-prompt", SYSTEM, "--output-format", "json", "--json-schema", json.dumps(SCHEMA), prompt_of(rec)]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=CWD, capture_output=True, text=True, timeout=600)
    try:
        out = json.loads(p.stdout)
        v = out.get("structured_output") or json.loads(out["result"])
        assert v["verdict"] in ("pass", "fail")
    except Exception as e:  # noqa: BLE001
        count_call("judge", key, False, (p.stdout + p.stderr)[-200:])
        raise RuntimeError("bad reply: " + (p.stdout + p.stderr)[-300:]) from e
    count_call("judge", key, True)
    row = {"key": key, "task": rec["task"], "trial": rec["trial"], "verdict": v["verdict"], "reasons": v["reasons"],
           "seconds": round(time.time() - t0, 1), "cost_usd": out.get("total_cost_usd"),
           "models": list((out.get("modelUsage") or {}).keys())}
    with lock, open(CACHE, "a") as f:
        f.write(json.dumps(row) + "\n")
    return row


def main():
    recs = load(os.path.join(HERE, "agent_cache.jsonl"))
    done = {r["key"] for r in load(CACHE)}
    todo = [r for r in sorted(recs, key=lambda r: (r["trial"], r["task"])) if key_of(r) not in done]
    print(f"{len(done)} judged, {len(todo)} to judge, {used()} of {BUDGET} calls used", flush=True)
    if len(sys.argv) < 2 or sys.argv[1] != "run":
        return
    n = int(sys.argv[2]) if len(sys.argv) > 2 else len(todo)
    todo = todo[:n]
    if used() + len(todo) > BUDGET:
        sys.exit("over the lesson's call budget")

    def one(r):
        if used() >= BUDGET:
            return
        try:
            j = call(r)
            print(r["task"], r["trial"], j["verdict"], j["seconds"], flush=True)
        except Exception as e:  # noqa: BLE001
            print("failed", r["task"], r["trial"], repr(e)[:300], flush=True)
            if "limit" in repr(e).lower():
                print("subscription limit reached: stopping", flush=True)
                os._exit(3)
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(one, todo))


if __name__ == "__main__":
    main()
