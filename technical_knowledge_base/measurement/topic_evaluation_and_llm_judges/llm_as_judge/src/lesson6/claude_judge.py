"""claude_judge.py: Claude as the judge, through `claude -p` (the subscription's command-line client; no API key).

One call per job (jobs.py: one pair of answers in one order). Every reply is cached in judge_cache.jsonl (this folder),
keyed by the sha256 of (model, system prompt, user prompt), so a build or a rerun never calls Claude again for a job it
has made. Only stories (TinyStories text, robin's answers) and MT-Bench's released questions and answers are sent;
nothing personal. The client runs from an empty folder with no tools, so it reads no other files.

  python3 claude_judge.py plan               how many calls are still to make
  python3 claude_judge.py run [--limit N]    make them (at most 2 at a time), resumable
Budget: at most 600 calls for the lesson (asserted).
"""
import concurrent.futures as cf, hashlib, json, os, subprocess, sys, threading, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobs as J  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "judge_cache.jsonl")
CWD = os.path.join(J.OUT, "claude_cwd")          # an empty folder
MODEL = "claude-sonnet-5-6"
MAX_CALLS = 600
ORDER = ["main", "mtb", "pad", "wording", "list", "nobrake"]
LOCK = threading.Lock()


def key_of(j):
    return hashlib.sha256(json.dumps([MODEL, j["system"], j["user"]]).encode()).hexdigest()[:24]


def load_cache():
    c = {}
    if os.path.exists(CACHE):
        for line in open(CACHE):
            r = json.loads(line)
            c[r["key"]] = r
    return c


def call(j):
    os.makedirs(CWD, exist_ok=True)
    cmd = ["claude", "-p", "--model", MODEL, "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
           "--system-prompt", j["system"], "--output-format", "json", j["user"]]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=CWD, capture_output=True, text=True, timeout=300)
    dt = time.time() - t0
    out = json.loads(r.stdout)
    return out["result"], round(dt, 2), list(out.get("modelUsage", {}).keys())


def todo_list():
    items, padded = J.load()
    pick = J.claude_pick(items, padded)
    jl = [j for j in J.jobs(items, padded) if j["k"] in pick[j["set"]]]
    jl.sort(key=lambda j: (ORDER.index(j["set"]), j["k"], j["order"]))
    return jl


def main():
    jl = todo_list()
    cache = load_cache()
    todo = [j for j in jl if key_of(j) not in cache]
    print(f"{len(jl)} jobs, {len(cache)} cached, {len(todo)} to call", flush=True)
    if sys.argv[1] == "plan":
        return
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else len(todo)
    todo = todo[:limit]
    assert len(cache) + len(todo) <= MAX_CALLS, "over the lesson's call budget"
    f = open(CACHE, "a")

    def one(n, j):
        try:
            text, dt, models = call(j)
        except Exception as e:  # noqa: BLE001
            print("failed", j["set"], j["k"], j["order"], repr(e)[:200], flush=True)
            time.sleep(5)
            return
        row = {"key": key_of(j), "set": j["set"], "k": j["k"], "order": j["order"], "verdict": J.parse(text),
               "text": text, "seconds": dt, "model": models}
        with LOCK:
            f.write(json.dumps(row) + "\n"); f.flush()
            print(n, j["set"], j["k"], j["order"], row["verdict"], dt, flush=True)
    with cf.ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda a: one(*a), enumerate(todo)))
    f.close()


if __name__ == "__main__":
    main()
