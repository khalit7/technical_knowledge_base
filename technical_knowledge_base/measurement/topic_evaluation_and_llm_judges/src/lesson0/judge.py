"""judge.py: Claude grades each answer, through `claude -p` (the subscription's command-line client; no API key).

One call per answer (pointwise): the request's three words and the answer go in; a JSON verdict comes out.
Every reply is cached in judge_cache.jsonl (this folder), keyed by the sha256 of (model, system prompt, user prompt,
repeat number), so a build or a rerun never calls Claude again for an answer it has graded. Stories only are sent:
TinyStories text and robin's answers; nothing personal.

  python3 judge.py plan                 how many calls are still to make
  python3 judge.py run [--limit N]      make them, sequentially (about 2 to 6 s each)
  python3 judge.py test <i> ...         grade items by index once (used to draft the prompt; cached as repeat -1)
Items come from $EVAL_L0/answers.json (prepare.py). Repeats: the first 5 prompts of each source are graded a second
time (repeat 1), to see whether the judge gives the same verdict again.
"""
import hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_BIG = os.environ.get("EVAL_L0", os.path.expanduser("~/kb_data/evaluation/l0"))
CACHE = os.path.join(HERE, "judge_cache.jsonl")
CWD = os.path.join(OUT_BIG, "judge_cwd")          # an empty folder: the client reads no project files
MODEL = "claude-sonnet-5-6"
MAX_CALLS = 300

SYSTEM = ("You grade answers written by a small language model that was trained on simple children's stories. "
          "Grade carefully and reply only in the JSON format you are given.")

USER = """The model was asked for a short story that uses these three words: {w}.

A good answer is a story that does both of these:
1. It uses all three words. Any form of a word counts (for example "ran" or "running" for "run"), as long as the word is used with a sensible meaning.
2. It reads well: sentences a reader would accept as written in simple English, and a story that makes sense from start to end. Simple language and small slips are fine. Broken grammar, a word forced in where it makes no sense, the same phrases repeated again and again, or a story that loses its thread are not.

The answer:
<answer>
{t}
</answer>

Reply with JSON: "uses_words" (true if all three words are used, by point 1), "reads_well" (true or false, by point 2), "good" (true only if both are true), "reason" (one short sentence)."""

SCHEMA = {"type": "object", "properties": {"uses_words": {"type": "boolean"}, "reads_well": {"type": "boolean"},
          "good": {"type": "boolean"}, "reason": {"type": "string"}}, "required": ["uses_words", "reads_well", "good", "reason"]}


def prompt_of(item):
    return USER.format(w=", ".join(f'"{x}"' for x in item["words"]), t=item["text"].strip())


def key_of(item, rep):
    h = hashlib.sha256(json.dumps([MODEL, SYSTEM, prompt_of(item), rep]).encode()).hexdigest()
    return h[:24]


def load_cache():
    c = {}
    if os.path.exists(CACHE):
        for line in open(CACHE):
            r = json.loads(line)
            c[r["key"]] = r
    return c


def call(item):
    os.makedirs(CWD, exist_ok=True)
    cmd = ["claude", "-p", "--model", MODEL, "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
           "--system-prompt", SYSTEM, "--output-format", "json", "--json-schema", json.dumps(SCHEMA), prompt_of(item)]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=CWD, capture_output=True, text=True, timeout=300)
    dt = time.time() - t0
    out = json.loads(r.stdout)
    v = out.get("structured_output")
    if v is None:
        v = json.loads(out["result"])
    models = list(out.get("modelUsage", {}).keys())
    return v, round(dt, 2), models


def jobs(items):
    J = [(i, 0) for i in range(len(items))]
    seen = {}
    for i, it in enumerate(items):           # repeats: first 5 prompts of each source
        seen.setdefault(it["source"], 0)
        if seen[it["source"]] < 5:
            J.append((i, 1))
            seen[it["source"]] += 1
    return J


def main():
    items = json.load(open(os.path.join(OUT_BIG, "answers.json")))
    cache = load_cache()
    cmd = sys.argv[1]
    if cmd == "test":
        todo = [(int(x), -1) for x in sys.argv[2:]]
    else:
        todo = jobs(items)
    todo = [(i, r) for i, r in todo if key_of(items[i], r) not in cache]
    print(f"{len(cache)} cached, {len(todo)} to call")
    if cmd == "plan":
        return
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else len(todo)
    assert len(cache) + min(limit, len(todo)) <= MAX_CALLS, "over the lesson's call budget"
    with open(CACHE, "a") as f:
        for n, (i, rep) in enumerate(todo[:limit]):
            it = items[i]
            try:
                v, dt, models = call(it)
            except Exception as e:  # noqa: BLE001
                print("failed", i, rep, repr(e)[:200]); time.sleep(5); continue
            row = {"key": key_of(it, rep), "source": it["source"], "prompt": it["prompt"], "repeat": rep,
                   "verdict": v, "seconds": dt, "model": models}
            f.write(json.dumps(row) + "\n"); f.flush()
            print(n, it["source"], it["prompt"], rep, v.get("good"), dt, flush=True)


if __name__ == "__main__":
    main()
