"""claude7.py: Claude as gold labeller (Opus) and as a judge under test (Sonnet), through `claude -p` (the
subscription's command-line client; no API key).

One call per job (jobs7.py: one pair in one order). Every reply is cached in claude_cache.jsonl (this folder), keyed
by the sha256 of (model, system prompt, user prompt), so nothing is paid twice. Lesson 6's 160 Sonnet verdicts on the
same 80 pairs with the same prompt are copied in once (import6), marked "from": "lesson6". Only stories (TinyStories
text, robin's answers) are sent; nothing personal. The client runs from an empty folder with no tools.

  python3 claude7.py import6
  python3 claude7.py plan  KIND SLICE MODEL         how many calls are still to make
  python3 claude7.py run   KIND SLICE MODEL [--limit N]   make them (two at a time), resumable
KIND: gold, base, ref, built, ...; SLICE: test, dev; MODEL: opus or sonnet. For gold, pairs the word rule decides
are skipped. Budget: at most 500 new calls for the lesson (asserted).
"""
import concurrent.futures as cf, hashlib, json, os, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jobs7 as J  # noqa: E402

CACHE = os.path.join(HERE, "claude_cache.jsonl")
CWD = os.path.join(J.OUT, "claude_cwd")          # an empty folder
MODELS = {"opus": "claude-opus-5-5", "sonnet": "claude-sonnet-5-6"}
MAX_NEW = 500
LOCK = threading.Lock()
L6 = os.path.normpath(os.path.join(HERE, "../../../llm_as_judge/src/lesson6/judge_cache.jsonl"))


def key_of(model, j):
    return hashlib.sha256(json.dumps([model, j["system"], j["user"]]).encode()).hexdigest()[:24]


def load_cache():
    c = {}
    if os.path.exists(CACHE):
        for line in open(CACHE):
            r = json.loads(line)
            c[r["key"]] = r
    return c


def import6():
    cache = load_cache()
    old = {json.loads(l)["key"]: json.loads(l) for l in open(L6)}
    n = 0
    with open(CACHE, "a") as f:
        for j in J.jobs("base", J.slice_keys("test")):
            k = key_of(MODELS["sonnet"], j)
            if k in cache or k not in old:
                continue
            r = old[k]
            f.write(json.dumps({"key": k, "kind": "base", "model": MODELS["sonnet"], "p": j["p"], "i": j["i"],
                                "order": j["order"], "verdict": r["verdict"], "text": r["text"], "seconds": r["seconds"],
                                "from": "lesson6"}) + "\n")
            n += 1
    print("imported", n)


def call(model, j):
    os.makedirs(CWD, exist_ok=True)
    cmd = ["claude", "-p", "--model", model, "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
           "--system-prompt", j["system"], "--output-format", "json", j["user"]]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=CWD, capture_output=True, text=True, timeout=300)
    dt = time.time() - t0
    out = json.loads(r.stdout)
    return out["result"], round(dt, 2), list(out.get("modelUsage", {}).keys())


def todo_list(kind, sl, model):
    R = J.load()
    keys = J.slice_keys(sl)
    if kind == "gold":
        keys = [(p, i) for p, i in keys if J.gold_rule(R[p], R[p]["pairs"][i]) is None]
    return J.jobs(kind, keys, R)


def main():
    if sys.argv[1] == "import6":
        return import6()
    kind, sl, model = sys.argv[2], sys.argv[3], MODELS[sys.argv[4]]
    jl = todo_list(kind, sl, model)
    cache = load_cache()
    new_so_far = sum(1 for r in cache.values() if r.get("from") != "lesson6")
    todo = [j for j in jl if key_of(model, j) not in cache]
    print(f"{kind} {sl} {model}: {len(jl)} jobs, {len(jl) - len(todo)} cached, {len(todo)} to call; "
          f"{new_so_far} new calls made so far", flush=True)
    if sys.argv[1] == "plan":
        return
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else len(todo)
    todo = todo[:limit]
    assert new_so_far + len(todo) <= MAX_NEW, "over the lesson's call budget"
    f = open(CACHE, "a")

    def one(n, j):
        try:
            text, dt, models = call(model, j)
        except Exception as e:  # noqa: BLE001
            print("failed", j["kind"], j["p"], j["i"], j["order"], repr(e)[:200], flush=True)
            time.sleep(5)
            return
        row = {"key": key_of(model, j), "kind": kind, "model": model, "p": j["p"], "i": j["i"], "order": j["order"],
               "verdict": J.parse(text), "text": text, "seconds": dt, "models_used": models}
        with LOCK:
            f.write(json.dumps(row) + "\n"); f.flush()
            print(n, kind, j["p"], j["i"], j["order"], row["verdict"], dt, flush=True)
    t0 = time.time()
    with cf.ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda a: one(*a), enumerate(todo)))
    f.close()
    print(f"done {len(todo)} in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
