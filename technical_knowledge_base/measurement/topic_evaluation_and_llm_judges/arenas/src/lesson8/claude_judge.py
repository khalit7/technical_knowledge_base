"""claude_judge.py: Claude as one voter in robin's arena, through `claude -p` (the subscription's command-line client).

The arena (out/schedule.json, written here): five players, robin-base, robin-sft, robin-dpo, robin-grpo and no-brake (the
GRPO run without its KL term, step 400). A battle is one held-out request p, answer 0 of each player, shown once in an
order drawn at random, as an arena shows it. The prompt is lesson 6's pairwise judge prompt, unchanged (imported from
llm_as_judge/src/lesson6/jobs.py, wording 1): its criteria, the stories marked off, reasons first, a verdict [[A]], [[B]]
or [[C]] (a tie) on the last line. So the battles lesson 6 already judged (robin-dpo against robin-grpo on 80 requests,
robin-dpo against no-brake on 20) are read from lesson 6's cache, never paid twice; for each, the order is drawn at
random here and the verdict for that order is taken.

The schedule is uneven on purpose, as an arena's sampler is: robin-sft meets mostly the two weakest-looking players
(robin-base, no-brake), robin-grpo mostly robin-dpo. Pairs and their battle counts are in SCHEDULE.

Every reply is cached in judge_cache.jsonl (this folder), keyed by the sha256 of (model, system prompt, user prompt), the
same key as lesson 6. Only robin's stories (TinyStories-style text) are sent; nothing personal. The client runs from an
empty folder with no tools.
  python3 claude_judge.py plan               how many calls are still to make
  python3 claude_judge.py run [--limit N]    make them (at most 2 at a time), resumable
Budget: at most 400 new calls (asserted).
"""
import concurrent.futures as cf, hashlib, json, os, random, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
L6 = os.path.normpath(os.path.join(HERE, "../../../llm_as_judge/src/lesson6"))
sys.path.insert(0, L6)
import jobs as J6  # noqa: E402  (lesson 6's prompts; read only)

OUT = os.environ.get("EVAL_L8", os.path.expanduser("~/kb_data/evaluation/l8"))
CACHE = os.path.join(HERE, "judge_cache.jsonl")
CACHE6 = os.path.join(L6, "judge_cache.jsonl")
CWD = os.path.join(OUT, "claude_cwd")          # an empty folder
MODEL = "claude-sonnet-5-6"
MAX_NEW = 400
LOCK = threading.Lock()
PLAYERS = ["robin-base", "robin-sft", "robin-dpo", "robin-grpo", "no-brake"]
# (x, y, battles); "reuse" marks pairs taken from lesson 6's judged requests
SCHEDULE = [("robin-dpo", "robin-grpo", "reuse6-main"), ("robin-dpo", "no-brake", "reuse6-nobrake"),
            ("robin-base", "robin-sft", 60), ("robin-sft", "no-brake", 40), ("robin-sft", "robin-dpo", 20),
            ("robin-sft", "robin-grpo", 20), ("robin-base", "robin-grpo", 20), ("robin-grpo", "no-brake", 20),
            ("robin-base", "robin-dpo", 20), ("robin-base", "no-brake", 20)]


def key_of(system, user):
    return hashlib.sha256(json.dumps([MODEL, system, user]).encode()).hexdigest()[:24]


def schedule():
    items = json.load(open(os.path.join(OUT, "items.json")))
    W, P = items["words"], items["players"]
    rng = random.Random(8)
    B = []
    for x, y, n in SCHEDULE:
        if n == "reuse6-main":
            ps = [p for p in range(200) if p % 5 in (0, 2)]
        elif n == "reuse6-nobrake":
            ps = [p for p in range(200) if p % 10 == 0]
        else:
            ps = sorted(rng.sample(range(200), n))
        for p in ps:
            flip = rng.random() < 0.5            # True: y's story is shown as A
            a, b = (y, x) if flip else (x, y)
            ta, tb = P[a]["text"][4 * p], P[b]["text"][4 * p]
            s, u = J6.robin_prompt(W[p], ta, tb, 1)
            B.append({"p": p, "A": a, "B": b, "x": x, "y": y, "reuse": isinstance(n, str), "key": key_of(s, u),
                      "system": s, "user": u})
    return B


def load_cache(path):
    c = {}
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            c[r["key"]] = r
    return c


def call(system, user):
    os.makedirs(CWD, exist_ok=True)
    cmd = ["claude", "-p", "--model", MODEL, "--safe-mode", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
           "--system-prompt", system, "--output-format", "json", user]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=CWD, capture_output=True, text=True, timeout=300)
    dt = time.time() - t0
    out = json.loads(r.stdout)
    return out["result"], round(dt, 2), list(out.get("modelUsage", {}).keys())


def main():
    B = schedule()
    json.dump([{k: v for k, v in b.items() if k not in ("system", "user")} for b in B],
              open(os.path.join(HERE, "out", "schedule.json"), "w"), indent=0)
    c6, c8 = load_cache(CACHE6), load_cache(CACHE)
    missing6 = [b for b in B if b["reuse"] and b["key"] not in c6]
    assert not missing6, f"{len(missing6)} reused battles not in lesson 6's cache"
    todo = [b for b in B if not b["reuse"] and b["key"] not in c8]
    print(f"{len(B)} battles, {sum(b['reuse'] for b in B)} from lesson 6, {len(c8)} cached here, {len(todo)} to call", flush=True)
    if sys.argv[1] == "plan":
        return
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else len(todo)
    todo = todo[:limit]
    assert len(c8) + len(todo) <= MAX_NEW, "over the lesson's call budget"
    f = open(CACHE, "a")

    def one(n, b):
        try:
            text, dt, models = call(b["system"], b["user"])
        except Exception as e:  # noqa: BLE001
            print("failed", b["p"], b["A"], b["B"], repr(e)[:200], flush=True)
            time.sleep(5)
            return
        row = {"key": b["key"], "p": b["p"], "A": b["A"], "B": b["B"], "verdict": J6.parse(text), "text": text,
               "seconds": dt, "model": models}
        with LOCK:
            f.write(json.dumps(row) + "\n"); f.flush()
            print(n, b["p"], b["A"], b["B"], row["verdict"], dt, flush=True)
    with cf.ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda a: one(*a), enumerate(todo)))
    f.close()


if __name__ == "__main__":
    main()
