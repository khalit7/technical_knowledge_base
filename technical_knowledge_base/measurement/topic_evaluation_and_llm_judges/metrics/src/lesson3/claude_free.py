"""claude_free.py: Claude grades guest answers WITHOUT the reference (reference-free), through `claude -p`.

60 calls at most: the first 30 answers of each guest model (in the eval's shuffled order). Each reply is cached in
claude_cache.jsonl (this folder), keyed by the sha256 of (model, system prompt, user prompt), so a rebuild never calls
Claude. Only public Natural Questions text and the guest's answers are sent.

  python3 claude_free.py plan | run
"""
import hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
L3 = os.environ.get("EVAL_L3", os.path.expanduser("~/kb_data/evaluation/l3"))
CACHE = os.path.join(HERE, "claude_cache.jsonl")
CWD = os.path.join(L3, "claude_cwd")              # an empty folder: the client reads no project files
MODEL = "claude-sonnet-5-6"
MAX_CALLS = 60
FILES = {"base": "qwen05b_nq.jsonl", "instruct": "qwen05i_nq.jsonl"}
SYSTEM = "You grade answers to general-knowledge questions. Reply only in the JSON format you are given."
USER = """Question: {q}?

Answer given:
<answer>
{a}
</answer>

Is the answer given correct? Reply with JSON: "correct" (true or false), "reason" (one short sentence)."""
SCHEMA = {"type": "object", "properties": {"correct": {"type": "boolean"}, "reason": {"type": "string"}},
          "required": ["correct", "reason"]}


def items():
    out = []
    for name, f in FILES.items():
        rows = [json.loads(l) for l in open(os.path.join(L3, f))][:30]
        out += [dict(r, model=name) for r in rows]
    return out


def prompt_of(r):
    return USER.format(q=r["question"], a=r["output"] or "(empty)")


def key_of(r):
    return hashlib.sha256(json.dumps([MODEL, SYSTEM, prompt_of(r)]).encode()).hexdigest()[:24]


def load_cache():
    return {json.loads(l)["key"]: json.loads(l) for l in open(CACHE)} if os.path.exists(CACHE) else {}


def call(r):
    os.makedirs(CWD, exist_ok=True)
    cmd = ["claude", "-p", "--model", MODEL, "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
           "--system-prompt", SYSTEM, "--output-format", "json", "--json-schema", json.dumps(SCHEMA), prompt_of(r)]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=CWD, capture_output=True, text=True, timeout=300)
    out = json.loads(p.stdout)
    v = out.get("structured_output") or json.loads(out["result"])
    return v, round(time.time() - t0, 2), list(out.get("modelUsage", {}).keys())


def main():
    cache = load_cache()
    todo = [r for r in items() if key_of(r) not in cache]
    print(f"{len(cache)} cached, {len(todo)} to call")
    if sys.argv[1] != "run":
        return
    assert len(cache) + len(todo) <= MAX_CALLS, "over the lesson's call budget"
    with open(CACHE, "a") as f:
        for r in todo:
            try:
                v, dt, models = call(r)
            except Exception as e:  # noqa: BLE001
                print("failed", r["index"], repr(e)[:200]); time.sleep(5); continue
            f.write(json.dumps({"key": key_of(r), "model": r["model"], "index": r["index"], "verdict": v,
                                "seconds": dt, "judge_model": models}) + "\n"); f.flush()
            print(r["model"], r["index"], v["correct"], dt, flush=True)


if __name__ == "__main__":
    main()
