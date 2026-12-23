"""ea.py: error analysis on robin-dpo's traffic (lesson 12, section 1): open coding, axial coding, counts, saturation.

The traces: 120 of robin-dpo's answers drawn at random from last month's traffic, as the gate's golden set will later
be: a request from the 200 held-out requests (uniform), written the way users write it (as trained 70%, reordered 20%,
capitalised 10%: an illustrative traffic mix, the same one drift.py starts from), and one of the 4 answers gen.py
sampled for it (uniform). Seeded (random.Random(12)), drawn without repeats. The reading order is the draw order.

1. Open coding: Claude (Sonnet) reads the traces 10 at a time, each with the request exactly as the user wrote it, and
   writes one short note per trace on what, if anything, is wrong, in its own words, with no list of categories
   (12 calls). In practice a person writes these notes; here Claude plays the reader so the run can be repeated.
2. Axial coding: Claude (Opus) reads all 120 notes at once, groups them into named failure modes (at most 8, each
   with a one-line definition) and assigns every note to the modes it describes (1 call).
3. Counts per mode, per phrasing; saturation: the trace at which each mode is first met in the reading order, and over
   1,000 seeded random reading orders (random.Random(2026 + i)) the trace by which every mode has appeared.

  python3 ea.py plan | run [--limit N] | analyse
Writes out/ea.json. Calls go through claude12.py (cache, budget).
"""
import json, os, random, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import claude12 as CL  # noqa: E402

BIG = CL.BIG
N_TRACES, BATCH = 120, 10
MIX = {"as_trained": 0.7, "reordered": 0.2, "capitalised": 0.1}
OPEN_MODEL, AXIAL_MODEL = "claude-sonnet-5-6", "claude-opus-5-5"

SYS_OPEN = "You read logs of a small story-writing model in production and write short, plain notes on what went wrong."
OPEN_HEAD = """Below are {n} traces from a small product: a tiny language model that writes a short children's story using the three words a user asks for. Each trace shows the user's request exactly as the user typed it, then the model's answer.

Read each trace and write ONE short note (one sentence, at most 25 words) on what, if anything, is wrong with the answer as a reply to this request. Use your own words; there is no list of categories. Be concrete (which word, what kind of problem). If nothing is wrong, write "fine".

End your reply with exactly one line per trace, in order, in this form and nothing after it:
T1: <note>
T2: <note>"""

SYS_AXIAL = "You turn free-text notes about a product's failures into a small set of named failure modes."
AXIAL_HEAD = """Below are {n} notes, one per trace, written while reading the answers of a tiny story-writing model (a user asks for a short children's story that uses three given words). "fine" means the reader found nothing wrong.

1. Group the notes into failure modes: at most 8, each with a short name (two to four words) and a one-line definition that would let someone else decide whether a new note belongs to it. Name them from what the notes say, not from a list you bring.
2. Assign every note to the failure modes it describes: none for "fine", one or more otherwise.

End your reply with the modes, then the assignments, in exactly this form and nothing after it:
MODE M1: <name> | <definition>
MODE M2: <name> | <definition>
N1: M2
N2: none
N3: M1, M4"""


def load_answers(release="robin-dpo"):
    rows = {}
    for ph in MIX:
        for line in open(os.path.join(BIG, f"ans_{release}_{ph}.jsonl")):
            r = json.loads(line)
            rows[(ph, r["p"], r["k"])] = r
    return rows


def request_text(ph, words):
    if ph == "reordered":
        words = list(reversed(words))
    if ph == "capitalised":
        words = [w.capitalize() for w in words]
    return "Words: " + ", ".join(words)


def traces():
    rng = random.Random(12)
    seen, out = set(), []
    phs, wts = list(MIX), list(MIX.values())
    while len(out) < N_TRACES:
        t = (rng.choices(phs, wts)[0], rng.randrange(200), rng.randrange(4))
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def open_jobs(rows, tr):
    J = []
    for b in range(0, len(tr), BATCH):
        body = OPEN_HEAD.format(n=len(tr[b:b + BATCH]))
        for i, t in enumerate(tr[b:b + BATCH]):
            r = rows[t]
            body += f"\n\n[Trace T{i + 1}]\nRequest: {request_text(t[0], r['words'])}\nAnswer:\n{r['text']}\n[End of trace T{i + 1}]"
        J.append({"model": OPEN_MODEL, "system": SYS_OPEN, "user": body, "tag": f"ea-open-{b // BATCH}"})
    return J


def parse_lines(text, prefix, n):
    got = {}
    for line in (text or "").splitlines():
        m = re.match(rf"\s*\**{prefix}(\d+)\**\s*:\s*(.+)$", line.strip())
        if m:
            got[int(m.group(1))] = m.group(2).strip()
    return [got.get(i + 1) for i in range(n)]


def notes(cache, rows, tr):
    out = []
    for j, b in zip(open_jobs(rows, tr), range(0, len(tr), BATCH)):
        rep = CL.reply(cache, j)
        n = len(tr[b:b + BATCH])
        out += parse_lines(rep, "T", n) if rep else [None] * n
    return out


def axial_job(nts):
    body = AXIAL_HEAD.format(n=len(nts)) + "\n"
    for i, s in enumerate(nts):
        body += f"\nN{i + 1}: {s}"
    return {"model": AXIAL_MODEL, "system": SYS_AXIAL, "user": body, "tag": "ea-axial"}


def parse_axial(text, n):
    modes, assign = {}, {}
    for line in (text or "").splitlines():
        s = line.strip().strip("*").strip()
        m = re.match(r"MODE\s+M(\d+)\s*:\s*(.+?)\s*\|\s*(.+)$", s)
        if m:
            modes[int(m.group(1))] = {"name": m.group(2).strip(), "definition": m.group(3).strip()}
            continue
        m = re.match(r"N(\d+)\s*:\s*(.+)$", s)
        if m:
            v = m.group(2).strip().lower()
            assign[int(m.group(1))] = [] if v.startswith("none") else [int(x) for x in re.findall(r"m(\d+)", v)]
    return modes, [assign.get(i + 1) for i in range(n)]


def main():
    rows = load_answers()
    tr = traces()
    cache = CL.load_cache()
    if sys.argv[1] in ("plan", "run"):
        jobs = open_jobs(rows, tr)
        nts = notes(cache, rows, tr)
        if all(nts):
            jobs.append(axial_job(nts))
        if sys.argv[1] == "plan":
            todo = [j for j in jobs if CL.reply(cache, j) is None]
            print(len(jobs), "jobs,", len(todo), "to call")
            return
        lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
        CL.run(jobs, limit=lim)
        return
    # analyse
    nts = notes(cache, rows, tr)
    assert all(nts), f"{sum(x is None for x in nts)} notes missing"
    rep = CL.reply(cache, axial_job(nts))
    assert rep, "axial coding not run yet"
    modes, asg = parse_axial(rep, len(nts))
    assert all(a is not None for a in asg), "an assignment is missing"
    names = sorted(modes)
    count = {m: sum(m in a for a in asg) for m in names}
    by_ph = {m: {ph: sum(m in a for a, t in zip(asg, tr) if t[0] == ph) for ph in MIX} for m in names}
    first = {m: next(i + 1 for i, a in enumerate(asg) if m in a) for m in names if count[m]}
    full = []
    for i in range(1000):
        order = list(range(len(asg)))
        random.Random(2026 + i).shuffle(order)
        need, got = {m for m in names if count[m]}, set()
        for pos, ix in enumerate(order):
            got |= set(asg[ix])
            if got >= need:
                full.append(pos + 1)
                break
    full.sort()
    res = {"n_traces": len(tr), "mix": MIX, "traces": [list(t) for t in tr],
           "per_phrasing": {ph: sum(t[0] == ph for t in tr) for ph in MIX},
           "fine": sum(not a for a in asg), "notes": nts, "assign": asg,
           "modes": {str(m): {**modes[m], "count": count[m], "by_phrasing": by_ph[m], "first_at": first.get(m)} for m in names},
           "saturation": {"this_order_all_modes_at": max(first.values()), "median": statistics.median(full),
                          "p90": full[int(0.9 * len(full)) - 1], "within_60": sum(x <= 60 for x in full),
                          "within_100": sum(x <= 100 for x in full), "orders": len(full)},
           "calls": {"open": len(open_jobs(rows, tr)), "axial": 1, "models": [OPEN_MODEL, AXIAL_MODEL]}}
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, "out/ea.json"), "w"), indent=1)
    for m in names:
        print(m, modes[m]["name"], count[m], by_ph[m], "first", first.get(m))
    print("fine", res["fine"], "saturation", res["saturation"])


if __name__ == "__main__":
    main()
