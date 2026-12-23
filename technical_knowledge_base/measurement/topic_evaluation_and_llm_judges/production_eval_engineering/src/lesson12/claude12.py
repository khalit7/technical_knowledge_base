"""claude12.py: every `claude -p` call of lesson 12 goes through here (the subscription's command-line client; no API key).

Each reply is cached in claude_cache.jsonl (this folder), one JSON line per call, keyed by the sha256 of (model, system
prompt, user prompt, repeat number): a call is never paid twice, and a run can stop and resume. The repeat number lets
the same prompt be sent again on purpose (the judge's rerun in judge.py); it is not part of the text sent.
Only robin's stories, the dataset's stories and notes about them are sent; nothing personal. The client runs from an
empty folder with no tools. At most 2 calls at a time; at most 400 calls for the whole lesson (asserted).
"""
import concurrent.futures as cf, hashlib, json, os, subprocess, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
BIG = os.environ.get("EVAL_L12", os.path.expanduser("~/kb_data/evaluation/l12"))
CACHE = os.path.join(HERE, "claude_cache.jsonl")
CWD = os.path.join(BIG, "claude_cwd")          # an empty folder
MAX_CALLS = 400
LOCK = threading.Lock()


def key_of(model, system, user, rep=0):
    return hashlib.sha256(json.dumps([model, system, user, rep]).encode()).hexdigest()[:24]


def load_cache():
    c = {}
    if os.path.exists(CACHE):
        for line in open(CACHE):
            r = json.loads(line)
            c[r["key"]] = r
    return c


def call(model, system, user):
    os.makedirs(CWD, exist_ok=True)
    cmd = ["claude", "-p", "--model", model, "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
           "--system-prompt", system, "--output-format", "json", user]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=CWD, capture_output=True, text=True, timeout=900)
    dt = time.time() - t0
    out = json.loads(r.stdout)
    return out["result"], round(dt, 2), list(out.get("modelUsage", {}).keys()), bool(out.get("is_error", False))


def run(jobs, limit=None, workers=2):
    """jobs: dicts with model, system, user, rep, tag. Makes the uncached ones (at most `limit`), 2 at a time."""
    cache = load_cache()
    todo = [j for j in jobs if key_of(j["model"], j["system"], j["user"], j.get("rep", 0)) not in cache]
    print(f"{len(jobs)} jobs, {len(jobs) - len(todo)} cached, {len(todo)} to call; {len(cache)} calls made so far", flush=True)
    if limit is not None:
        todo = todo[:limit]
    assert len(cache) + len(todo) <= MAX_CALLS, "over the lesson's call budget"
    f = open(CACHE, "a")

    def one(j):
        k = key_of(j["model"], j["system"], j["user"], j.get("rep", 0))
        try:
            text, dt, models, err = call(j["model"], j["system"], j["user"])
        except Exception as e:  # noqa: BLE001  (a failed call is reported and not cached; rerun to retry)
            print("call failed:", j.get("tag"), repr(e)[:200], flush=True)
            return
        if err:
            print("error reply (not cached):", j.get("tag"), (text or "")[:200], flush=True)
            if "limit" in (text or "").lower():
                print("LIMIT: stopping; what is cached stays", flush=True)
                os._exit(3)
            return
        with LOCK:
            f.write(json.dumps({"key": k, "tag": j.get("tag"), "rep": j.get("rep", 0), "model": models, "seconds": dt,
                                "reply": text}) + "\n")
            f.flush()
        print(j.get("tag"), dt, "s", flush=True)

    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(one, todo))
    f.close()


def reply(cache, j):
    r = cache.get(key_of(j["model"], j["system"], j["user"], j.get("rep", 0)))
    return r["reply"] if r else None
