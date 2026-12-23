"""gold.py: the gold measure, Claude Opus with lesson 7's rubric and the dataset's story as a reference, grading every
answer best-of-n picks (picks.py), through `claude -p` (the subscription's command-line client; no API key).

One call grades all the stories picked for one request at once (a list, each story graded on its own against the
rubric, not compared), so that 80 requests cost 160 calls, not thousands. Every list is graded twice, in a shuffled
order and in the reverse of that order (both orders, as lesson 7's gold labeller judged each pair twice); a story's gold
value counts each order's verdict half. Lesson 7's two gold-slice stories for the request (robin-dpo's and robin-grpo's
answer 0) are added to the list, so the list grades can be checked against lesson 7's pairwise gold labels.

The rubric is lesson 7's (building_a_judge/src/lesson7/jobs7.py RUBRIC: step 1 the words, step 2 the reading level 1 to
4 with its four anchors), imported and reworded only where it spoke of two stories. The reply ends with one line per
story, "S<i>: yes|no <level>"; parse() reads them.

Every reply is cached in claude_cache.jsonl (this folder), keyed by the sha256 of (model, system prompt, user prompt).
Only stories (TinyStories-style text, robin's answers) are sent; nothing personal. The client runs from an empty folder
with no tools.
  python3 gold.py plan               how many calls are still to make
  python3 gold.py run [--limit N]    make them (at most 2 at a time), resumable
Budget: at most 400 new calls for the lesson (asserted).
"""
import concurrent.futures as cf, hashlib, json, os, random, re, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
L7 = os.path.normpath(os.path.join(HERE, "../../../building_a_judge/src/lesson7"))
sys.path.insert(0, L7)
import jobs7 as J7  # noqa: E402  (lesson 7's rubric and gold-slice items; read only)

BIG = os.environ.get("EVAL_L9", os.path.expanduser("~/kb_data/evaluation/l9"))
CACHE = os.path.join(HERE, "claude_cache.jsonl")
CWD = os.path.join(BIG, "claude_cwd")          # an empty folder
MODEL = "claude-opus-5-5"
MAX_NEW = 400
LOCK = threading.Lock()

SYS = ("You grade answers written by small language models that were trained on simple children's stories. "
       "Grade carefully.")

HEAD = """Each model was asked for a short story that uses these three words: {w}.

Grade each story on its own, in two steps.

Step 1, the words. Does the story use all three words? Any form of a word counts (for example "ran" or "running" for "run"), as long as each is used with a sensible meaning.

Step 2, how it reads. Give the story one level:"""

TAIL = """

Grade every story above on its own; do not rank them against each other. For each story, write one short sentence on its words and how it reads. Then end your reply with exactly one line per story, in order, in this form and nothing after it:
S1: yes 3
S2: no 1
where yes or no answers step 1 (all three words used sensibly) and the number is the step 2 level."""


def levels_text():
    """Lesson 7's four levels with their anchors, verbatim."""
    r = J7.RUBRIC
    return r[r.index("4 Reads well"):r.index("\n\nThe better story")]


def user_prompt(words, ref, stories):
    body = HEAD.format(w=J7.words_str(words)) + "\n" + levels_text() + J7.REF.format(r=ref)
    for i, s in enumerate(stories):
        body += f"\n\n[The Start of Story S{i + 1}]\n{s}\n[The End of Story S{i + 1}]"
    return body + TAIL


def key_of(user):
    return hashlib.sha256(json.dumps([MODEL, SYS, user]).encode()).hexdigest()[:24]


def parse(text, m):
    got = {}
    for line in (text or "").splitlines():
        mm = re.match(r"\s*\**\s*S(\d+)\s*\**\s*:\s*\**\s*(yes|no)\s*\**[\s,;]*\**\s*([1-4])\b", line.strip(), re.I)
        if mm:
            got[int(mm.group(1))] = (mm.group(2).lower() == "yes", int(mm.group(3)))
    if all(i + 1 in got for i in range(m)):
        return [got[i + 1] for i in range(m)]
    return None


def jobs():
    """Two jobs (orders) per request; the story list comes from picks.py's out/picks.json."""
    picks = json.load(open(os.path.join(HERE, "out", "picks.json")))
    pool = {}
    for line in open(os.path.join(BIG, "pool_robin-sft.jsonl")):
        r = json.loads(line)
        pool[(r["p"], r["k"])] = r["text"]
    items = J7.load()
    J = []
    for p_s, ks in sorted(picks["by_prompt"].items(), key=lambda kv: int(kv[0])):
        p = int(p_s)
        e = items[p]
        q = e["pairs"][0]
        stories = [("pool", k, pool[(p, k)]) for k in ks] + [("l7dpo", 0, q["dpo"]), ("l7grpo", 0, q["grpo"])]
        rng = random.Random(9000 + p)
        order = list(range(len(stories))); rng.shuffle(order)
        for o, ordr in enumerate((order, order[::-1])):
            lst = [stories[i] for i in ordr]
            u = user_prompt(e["words"], e["ref"], [s[2] for s in lst])
            J.append({"p": p, "order": o, "ids": [[s[0], s[1]] for s in lst], "user": u, "key": key_of(u)})
    # review round 1: owl's picks not graded above, in their own lists with lesson 7's two stories (same rubric, two orders)
    for p_s, ks in sorted(picks.get("by_prompt_extra", {}).items(), key=lambda kv: int(kv[0])):
        if not ks:
            continue
        p = int(p_s)
        e = items[p]
        q = e["pairs"][0]
        stories = [("pool", k, pool[(p, k)]) for k in ks] + [("l7dpo", 0, q["dpo"]), ("l7grpo", 0, q["grpo"])]
        rng = random.Random(9500 + p)
        order = list(range(len(stories))); rng.shuffle(order)
        for o, ordr in enumerate((order, order[::-1])):
            lst = [stories[i] for i in ordr]
            u = user_prompt(e["words"], e["ref"], [s[2] for s in lst])
            J.append({"p": p, "order": 10 + o, "ids": [[s[0], s[1]] for s in lst], "user": u, "key": key_of(u)})
    return J


def load_cache():
    c = {}
    if os.path.exists(CACHE):
        for line in open(CACHE):
            r = json.loads(line)
            c[r["key"]] = r
    return c


def call(user):
    os.makedirs(CWD, exist_ok=True)
    cmd = ["claude", "-p", "--model", MODEL, "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
           "--system-prompt", SYS, "--output-format", "json", user]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=CWD, capture_output=True, text=True, timeout=600)
    dt = time.time() - t0
    out = json.loads(r.stdout)
    return out["result"], round(dt, 2), list(out.get("modelUsage", {}).keys()), out.get("is_error", False)


def main():
    jl = jobs()
    cache = load_cache()
    todo = [j for j in jl if j["key"] not in cache]
    print(f"{len(jl)} jobs, {len(jl) - len(todo)} cached, {len(todo)} to call; {len(cache)} new calls made so far", flush=True)
    if sys.argv[1] == "plan":
        return
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else len(todo)
    todo = todo[:limit]
    assert len(cache) + len(todo) <= MAX_NEW, "over the lesson's call budget"
    f = open(CACHE, "a")

    def one(n, j):
        try:
            text, dt, models, err = call(j["user"])
        except Exception as e:  # noqa: BLE001
            print("failed", j["p"], j["order"], repr(e)[:300], flush=True)
            time.sleep(5)
            return
        if err or parse(text, len(j["ids"])) is None:
            print("unreadable", j["p"], j["order"], (text or "")[-300:].replace("\n", " | "), flush=True)
            if err and ("limit" in (text or "").lower()):
                print("LIMIT: stopping", flush=True)
                os._exit(3)
        row = {"key": j["key"], "p": j["p"], "order": j["order"], "ids": j["ids"], "model": MODEL,
               "grades": parse(text, len(j["ids"])), "text": text, "seconds": dt, "models_used": models}
        with LOCK:
            f.write(json.dumps(row) + "\n"); f.flush()
            print(n, j["p"], j["order"], len(j["ids"]), dt, flush=True)
    t0 = time.time()
    with cf.ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda a: one(*a), enumerate(todo)))
    f.close()
    print(f"done {len(todo)} in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
