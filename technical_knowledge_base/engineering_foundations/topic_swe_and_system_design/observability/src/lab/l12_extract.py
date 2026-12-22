"""From the raw logs of run incident (kept outside the repo, ~/kb_data/swe/l12/) to the small file the page draws from:
../runs/l12_lines.json, one entry per message: when it arrived (s), how long its answer took to start (ms), whose it was; and the
same for the opened chats, as counts; how long all of the app's connections waited for a lock at once; and Postgres's report of the wait of the slow message that the page follows. A message belongs to the phase in which it arrived."""
import bisect
import calendar
import json
import os
import re
import statistics
import time
from datetime import datetime

HERE, BIG = os.path.dirname(os.path.abspath(__file__)), os.path.expanduser("~/kb_data/swe/l12")
INC = json.load(open(f"{HERE}/../runs/l12_incident.json"))["repeats"]
clock = lambda l: calendar.timegm(time.strptime(l[:19], "%Y-%m-%d %H:%M:%S")) + float("0." + l[20:23])


def wait_report(rep):
    """The four lines Postgres wrote 1 s after the slow message's UPDATE began, and when the connection that held the lock was made."""
    t = INC[rep]["traces"]["slow"]
    due = t["start_wall"] + next(s["start_us"] for s in t["spans"] if "UPDATE credits" in (s["sql"] or "")) / 1e6 + 1
    pg = open(f"{BIG}/pg_{rep}.log").read().splitlines()
    i = min((i for i, l in enumerate(pg) if "still waiting for ShareLock" in l), key=lambda i: abs(clock(pg[i]) - due))
    pid = re.search(r"holding the lock: (\d+)", pg[i + 1])[1]
    me = re.search(r"process (\d+) still", pg[i])[1]
    got = next(l for l in pg[i:] if f"process {me} acquired ShareLock" in l)
    # the job's own line about the transaction we waited for: the batch that ended when the wait did
    job = min(INC[rep]["jobs"]["0"], key=lambda b: abs(datetime.fromisoformat(b["time"]).timestamp() - clock(got)))
    return {"got": got, "job": job, "job_off_ms": round((datetime.fromisoformat(job["time"]).timestamp() - clock(got)) * 1000),
            "update_start": round(due - 1, 3), "arrived": round(t["start_wall"], 3), "due": round(due, 3), "got_at": clock(got),
            "off_ms": round((clock(pg[i]) - due) * 1000), "lines": pg[i:i + 4], "holder": pid,
            "connected": next(l for l in pg if f"[{pid}]" in l and "connection authorized" in l)}


def pool_full(rep, w0, size=10):
    """When all of the app's connections waited for a lock at the same time: [second of the run, how long]. Only waits that Postgres
    logged (over 1 s) are known, each from its "still waiting" line (minus the time waited) to its "acquired" line: a lower bound."""
    since, spans, ev = {}, [], []
    for l in open(f"{BIG}/pg_{rep}.log"):
        m = re.search(r"process (\d+) (still waiting for|acquired) \w+ on .* after ([\d.]+) ms", l)
        if m and m[2] != "acquired":
            since.setdefault(m[1], clock(l) - float(m[3]) / 1000)
        elif m:
            spans.append((since.pop(m[1], clock(l) - float(m[3]) / 1000), clock(l)))
    for a, b in spans:
        ev += [(a, 1), (b, -1)]
    n, last, most, full = 0, 0, 0, []
    for t, d in sorted(ev):
        if n == size:
            full.append([round(last - w0, 3), round(t - last, 3)])
        n, last = n + d, t
        most = max(most, n)
    return {"most_at_once": most, "all_waiting": full}


def waiting(spans):
    """The gauge requests_waiting, second by second, rebuilt from the log: how many requests had arrived and not started their answer."""
    a, b = sorted(s for s, _ in spans), sorted(e for _, e in spans)
    at = lambda t: bisect.bisect_right(a, t) - bisect.bisect_right(b, t)
    look = lambda x, y: [at(x + k / 100) for k in range((y - x) * 100)]
    return {k: {"median": statistics.median(v), "max": max(v)} for k, v in (("A", look(5, 60)), ("B", look(62, 180)), ("F", look(190, 265)))}


def access(rep):
    """The server's own lines around the slow message: two before, its own (checked by the user's conversation numbers), one after."""
    g = INC[rep]["traces"]["slow"]["log"]
    ls = open(f"{BIG}/app_{rep}.log").read().splitlines()
    j = next(i for i, l in enumerate(ls) if g["request_id"] in l)
    info = [i for i, l in enumerate(ls) if l.startswith("INFO:") and "/messages" in l]
    k = next(n for n, i in enumerate(info) if i > j)
    cid = int(re.search(r"conversations/(\d+)/", ls[info[k]])[1])
    assert (cid - 1) // 10 + 1 == g["user"] and "POST" in ls[info[k]], (cid, g["user"])
    return [ls[i] for i in info[k - 2:k + 2]]


out = []
for rep in range(3):
    w0 = json.load(open(f"{BIG}/client_{rep}.json"))["wall0"]
    sends, reads, bad, spans = [], [], 0, []
    for line in open(f"{BIG}/app_{rep}.log"):
        if not line.startswith("{"):
            continue
        x = json.loads(line)
        if x["route"] not in ("send", "read"):
            continue
        e = datetime.fromisoformat(x["time"]).timestamp() - w0
        spans.append((e - x["answer_start_ms"] / 1000, e))
        s = round(spans[-1][0], 2)
        bad += x["status"] != 200
        (sends if x["route"] == "send" else reads).append((s, x["answer_start_ms"], x["user"], line.strip() if x["answer_start_ms"] > 2000 and x["route"] == "send" else None))
    out.append({"sends": [[s, ms, u] for s, ms, u, _ in sends], "read_s": [s for s, *_ in reads], "read_ms": [ms for _, ms, *_ in reads], "pool": pool_full(rep, w0), "waiting": waiting(spans), "not_200": bad,
                "wait": wait_report(rep), "access": access(rep), "slow_lines": [x[3] for x in sends if x[3]][:5]})
# the containers' addresses say nothing here: masked in both files
mask = lambda t: re.sub(r"\b172\.\d+\.\d+\.\d+", "(address)", t)
raw = open(f"{HERE}/../runs/l12_incident.json").read()
open(f"{HERE}/../runs/l12_incident.json", "w").write(mask(raw))
out = json.loads(mask(json.dumps(out)))
json.dump({"name": "lines", "repeats": out}, open(f"{HERE}/../runs/l12_lines.json", "w"), separators=(",", ":"))
