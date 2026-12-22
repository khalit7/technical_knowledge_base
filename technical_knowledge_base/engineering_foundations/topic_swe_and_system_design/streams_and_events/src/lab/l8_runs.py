"""Lesson 8's runs: the app's Postgres and three Kafka brokers together, with senders, a relay, consumers and saga workers
as separate processes that are killed on purpose (l8_proc.py; the code under test is l8_code.py, which the page prints).

  P=~/kb_data/swe/venv/bin/python; OWNER=swe-l8 KB_SCRATCH=~/kb_data/swe/scratch $P l8_runs.py <run> [<run> ...]
Runs (three repeats each; written to ../runs/l8_<run>.json; the stacks start under the docker lock and always stop):
  dual     1,000 requests, each storing a message and publishing an event; the sender is killed with probability 5% between
           the two writes: commit then publish, publish then commit
  outbox   the same 1,000 requests with the event written in the same transaction; a relay publishes it (killed with
           probability 5% per batch between Kafka's answer and the mark; batches of 10 and of 1); the usage service
           consumes it (killed with probability 1% inside its transaction, 1% after it; it saves its offset every 20 events)
  cost     no crash: time of the send transaction with and without the outbox row, and with a publish inside the request;
           the delay from the send to the usage service at 222 messages a second; the relay's top speed
  order    four senders, 20 users, two relays at once: FOR UPDATE against FOR UPDATE SKIP LOCKED (events out of order)
  replay   200,000 events read by one group, then by a second group started later
  keys     12 events from four users: which partition each goes to, and the order one consumer reads them in
  group    300 events a second; consumers 1, 2, 3 of a group; consumer 2 killed or stopped: how long its partition waits
  join     300 events a second; consumers join one by one, saving their offset or not before giving a partition up
  saga     1,000 upgrades across three services, a crash with probability 5% after each call: inline against a saga
Machine: the course world's (world README): Postgres on cores 8 and 9 (2 CPUs), Kafka nodes 1 CPU each, these processes on
cores 4 to 7. Counts are exact for each repeat; timings rough."""
import json
import os
import random
import shutil
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../src/world"))
sys.path.insert(0, os.path.join(WORLD, "harness"))
os.environ.setdefault("OWNER", "swe-l8")
import world as W  # noqa: E402
import psycopg  # noqa: E402
from confluent_kafka import Consumer, Producer, TopicPartition  # noqa: E402
from confluent_kafka.admin import AdminClient, NewTopic  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "../runs"))
BIG = os.path.expanduser("~/kb_data/swe/l8/logs")
BOOT = "127.0.0.1:59091,127.0.0.1:59092,127.0.0.1:59093"
DSN = "postgresql://app:app@127.0.0.1:55432/"
REPEATS = int(os.environ.get("REPEATS", 3))
TOPIC = "messages"
PARTS = 3


# ---------------------------------------------------------------- helpers
def proc(role, **cfg):
    return subprocess.Popen([sys.executable, os.path.join(HERE, "l8_proc.py"), role, json.dumps(cfg)],
                            cwd=HERE, stderr=open(os.path.join(BIG, "stderr.log"), "a"))


def supervise(items, done, timeout):
    """items: {name: (role, cfg)}. Restart any process that was killed (exit -9), like a process supervisor, until done()."""
    ps = {k: proc(r, **c) for k, (r, c) in items.items()}
    restarts = {k: 0 for k in items}
    t0 = time.time()
    try:
        while not done(ps):
            if time.time() - t0 > timeout:
                raise TimeoutError(f"not done in {timeout} s")
            for k, p in ps.items():
                rc = p.poll()
                if rc == -9:
                    restarts[k] += 1
                    ps[k] = proc(items[k][0], **items[k][1])
                elif rc not in (None, 0):
                    raise RuntimeError(f"{k} failed with {rc}: see {BIG}/stderr.log")
            time.sleep(0.02)
    finally:
        for p in ps.values():
            if p.poll() is None:
                p.send_signal(signal.SIGTERM)
        for p in ps.values():
            try:
                p.wait(15)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
    return restarts


def fresh(tag):
    d = os.path.join(BIG, tag)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    return lambda n: os.path.join(d, n)


def log_of(path):
    out = []
    for line in open(path) if os.path.exists(path) else []:
        try:
            out.append(json.loads(line))
        except ValueError:                       # a line cut by a kill
            pass
    return out


def make_topic(name=TOPIC, parts=PARTS):
    a = AdminClient({"bootstrap.servers": BOOT})
    if name in a.list_topics(timeout=10).topics:
        a.delete_topics([name])[name].result(30)
        W.wait_until(lambda: name not in a.list_topics(timeout=5).topics, 30, 0.2, "topic deleted")
        time.sleep(1)
    a.create_topics([NewTopic(name, parts, 3, config={"min.insync.replicas": "2"})])[name].result(30)
    W.wait_until(lambda: len(a.list_topics(name, timeout=5).topics[name].partitions) == parts
                 and all(p.leader >= 0 for p in a.list_topics(name, timeout=5).topics[name].partitions.values()), 30, 0.2, "topic")


def read_topic(name=TOPIC, parts=PARTS, group="counter"):
    """Every event of the topic, by partition, from offset 0 to the end."""
    c = Consumer({"bootstrap.servers": BOOT, "group.id": group, "enable.auto.commit": False})
    ends = {p: c.get_watermark_offsets(TopicPartition(name, p), timeout=10)[1] for p in range(parts)}
    c.assign([TopicPartition(name, p, 0) for p in range(parts)])
    got = {p: [] for p in range(parts)}
    t = time.time()
    while any(len(got[p]) < ends[p] for p in ends):
        if time.time() - t > 60:
            raise TimeoutError("reading the topic")
        for m in c.consume(500, 0.5):
            if not m.error():
                got[m.partition()].append(json.loads(m.value()))
    c.close()
    return got


def pg(dbname="app"):
    return psycopg.connect(DSN + dbname, autocommit=True)


def reset_dbs():
    with pg() as c:
        for d in ("usage_db", "payments", "mail"):
            c.execute(f"DROP DATABASE IF EXISTS {d} WITH (FORCE)")
            c.execute(f"CREATE DATABASE {d}")
        c.execute("TRUNCATE outbox RESTART IDENTITY")
        c.execute("DELETE FROM messages WHERE id > 600000")
        c.execute("SELECT setval('messages_id_seq', 600000)")
        c.execute("UPDATE credits SET balance = 100000 WHERE user_id <= 1000")      # nobody runs out of credit during a run
        c.execute("DROP TABLE IF EXISTS sagas")
        c.execute("CREATE TABLE sagas (id bigint PRIMARY KEY, user_id bigint NOT NULL, step text NOT NULL DEFAULT 'charge', "
                  "claim_no integer NOT NULL DEFAULT 0, lease_until timestamptz)")
    with pg("usage_db") as c:
        c.execute("CREATE TABLE counted (message_id bigint PRIMARY KEY)")
        c.execute("CREATE TABLE usage (user_id bigint PRIMARY KEY, messages integer NOT NULL)")
        c.execute("CREATE TABLE usage_nocheck (user_id bigint PRIMARY KEY, messages integer NOT NULL)")
        c.execute("CREATE TABLE accounts (user_id bigint PRIMARY KEY, suspended boolean NOT NULL, monthly_quota integer NOT NULL)")
        c.execute("CREATE TABLE upgrades (saga_id bigint PRIMARY KEY, outcome text NOT NULL)")
    with pg("payments") as c:
        c.execute("CREATE TABLE charges (saga_id bigint PRIMARY KEY, user_id bigint NOT NULL, cents integer NOT NULL, status text NOT NULL)")
    with pg("mail") as c:
        c.execute("CREATE TABLE emails (saga_id bigint PRIMARY KEY, user_id bigint NOT NULL)")


def compare(got):
    """The app's messages against the events in Kafka."""
    with pg() as c:
        stored = {r[0] for r in c.execute("SELECT id FROM messages WHERE id > 600000")}
    ids = [e["message_id"] for p in got.values() for e in p]
    u = set(ids)
    return {"stored": len(stored), "events": len(ids), "lost": len(stored - u), "phantom": len(u - stored),
            "duplicates": len(ids) - len(u)}


class Both:
    """The app's Postgres and the Kafka stack, under one hold of the docker lock."""
    def __enter__(self):
        self.k = W.Lab("kafka")
        self.k.__enter__()
        try:
            self.p = W.Lab("core", services=["pg"], hold_lock=False)
            self.p.__enter__()
        except BaseException:
            self.k.__exit__(None, None, None)
            raise
        self.env = {"kafka": self.k.env, "core": self.p.env}
        return self

    def __exit__(self, *a):
        try:
            self.p.__exit__(None, None, None)
        finally:
            self.k.__exit__(None, None, None)


def save(name, data, lab):
    import confluent_kafka
    d = {"run": name, "date": time.strftime("%Y-%m-%d %H:%M:%S"), "setup": __doc__, "machine": W.machine(), "env": lab.env,
         "client": {"confluent_kafka": confluent_kafka.version()[0], "librdkafka": confluent_kafka.libversion()[0],
                    "psycopg": psycopg.__version__}, **data}
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, f"l8_{name}.json"), "w").write(json.dumps(d, indent=1) + "\n")
    W.log("wrote", name)


# ---------------------------------------------------------------- the runs
def dual(lab):
    res = []
    for design in ("commit_first", "publish_first"):
        for rep in range(REPEATS):
            f = fresh(f"dual_{design}_{rep}")
            reset_dbs()
            make_topic()
            cfg = dict(design=design, start=0, end=1000, seed=rep + 1, crash={"between": 0.05}, progress=f("progress"), log=f("s.log"))
            supervise({"sender": ("sender", cfg)}, lambda ps: ps["sender"].poll() == 0, 300)
            r = {"design": design, "repeat": rep, "requests": 1000, "crashes": sum(e["ev"] == "crash" for e in log_of(f("s.log"))),
                 **compare(read_topic())}
            W.log(json.dumps(r))
            res.append(r)
    save("dual", {"runs": res}, lab)


def outbox(lab):
    res = []
    for batch in (10, 1):
        for rep in range(REPEATS):
            f = fresh(f"outbox_{batch}_{rep}")
            reset_dbs()
            make_topic()
            items = {"sender": ("sender", dict(design="outbox", start=0, end=1000, seed=rep + 1, crash={"between": 0.05},
                                               progress=f("progress"), log=f("s.log"))),
                     "relay": ("relay", dict(batch=batch, crash={"relay": 0.05}, log=f("r.log"), seed=rep + 1)),
                     "usage": ("usage", dict(group=f"usage-{batch}-{rep}", crash={"inside": 0.01, "before_offset": 0.01},
                                             log=f("u.log"), seed=rep + 1))}
            # The sender is much faster than the relay's restarts, so fill the outbox first: batches are then full.
            supervise({"sender": items.pop("sender")}, lambda ps: ps["sender"].poll() == 0, 300)

            def done(ps):
                with pg() as c, pg("usage_db") as u:
                    left = c.execute("SELECT count(*) FROM outbox WHERE published_at IS NULL").fetchone()[0]
                    if left:
                        return False
                    n = sum(1 for _ in open(f("u.log"))) if os.path.exists(f("u.log")) else 0
                    if u.execute("SELECT count(*) FROM counted").fetchone()[0] < 1000:
                        return False
                adm = Consumer({"bootstrap.servers": BOOT, "group.id": f"usage-{batch}-{rep}"})
                try:
                    com = adm.committed([TopicPartition(TOPIC, p) for p in range(PARTS)], timeout=10)
                    return all(max(0, x.offset) >= adm.get_watermark_offsets(TopicPartition(TOPIC, x.partition), timeout=10)[1] for x in com)
                finally:
                    adm.close()
            supervise(items, done, 400)
            ul, rl = log_of(f("u.log")), log_of(f("r.log"))
            with pg() as c, pg("usage_db") as u:
                truth = dict(c.execute("SELECT c.user_id, count(*) FROM messages m JOIN conversations c ON c.id = m.conversation_id "
                                       "WHERE m.id > 600000 GROUP BY 1").fetchall())
                usage = dict(u.execute("SELECT user_id, messages FROM usage").fetchall())
                nocheck = dict(u.execute("SELECT user_id, messages FROM usage_nocheck").fetchall())
            crash = lambda l, w: sum(e["ev"] == "crash" and e["where"] == w for e in l)
            r = {"batch": batch, "repeat": rep, "requests": 1000,
                 "sender_crashes": sum(e["ev"] == "crash" for e in log_of(f("s.log"))), "relay_crashes": crash(rl, "relay"),
                 "usage_crashes_inside": crash(ul, "inside"), "usage_crashes_before_offset": crash(ul, "before_offset"),
                 **compare(read_topic()), "counted": sum(usage.values()), "counted_without_check": sum(nocheck.values()),
                 "users": len(truth), "users_right": sum(usage.get(k) == v for k, v in truth.items()),
                 "users_wrong_without_check": sum(nocheck.get(k) != v for k, v in truth.items())}
            W.log(json.dumps(r))
            res.append(r)
    save("outbox", {"runs": res}, lab)


def cost(lab):
    res = []
    for rep in range(REPEATS):
        r = {"repeat": rep}
        for design in ("message_only", "outbox", "commit_first"):
            f = fresh(f"cost_{design}_{rep}")
            reset_dbs()
            make_topic()
            cfg = dict(design=design, start=0, end=2000, seed=rep + 1, progress=f("progress"), log=f("s.log"), time=True)
            supervise({"s": ("sender", cfg)}, lambda ps: ps["s"].poll() == 0, 300)
            r[design + "_ms"] = W.summarize([e["ms"] for e in log_of(f("s.log")) if e["ev"] == "sent"][200:])
        # delay at the busy hour's rate: 222 messages a second for 30 s, two senders; the reader saves its offset every 20
        # events (as printed), then after every event
        for every, key in ((20, "delay_ms"), (1, "delay_save_each_ms")):
            f = fresh(f"delay_{every}_{rep}")
            reset_dbs()
            make_topic()
            items = {f"s{i}": ("sender", dict(design="outbox", start=i * 10_000, end=i * 10_000 + 3330, rate=111, seed=rep + 1, stamp=True,
                                              progress=f(f"p{i}"), log=f(f"s{i}.log"))) for i in (0, 1)}
            items["relay"] = ("relay", dict(batch=100, log=f("r.log")))
            items["usage"] = ("usage", dict(group=f"delay-{every}-{rep}", save_every=every, log=f("u.log")))

            def done(ps):
                with pg("usage_db") as u:
                    return u.execute("SELECT count(*) FROM counted").fetchone()[0] >= 6660
            supervise(items, done, 200)
            d = [e["delay"] * 1000 for e in log_of(f("u.log")) if e["ev"] == "event"]
            r[key] = W.summarize(d[1000:])             # after the consumer has joined its group
        # the relay's top speed: 20,000 rows waiting, batches of 100
        reset_dbs()
        make_topic()
        with pg() as c:
            c.execute("INSERT INTO outbox (topic, payload) SELECT 'messages', jsonb_build_object('message_id', g, 'user_id', g % 200 + 1) "
                      "FROM generate_series(1, 20000) g")
        f = fresh(f"speed_{rep}")

        def drained(ps):
            with pg() as c:
                return c.execute("SELECT count(*) FROM outbox WHERE published_at IS NULL").fetchone()[0] == 0
        supervise({"relay": ("relay", dict(batch=100, log=f("r.log")))}, drained, 200)
        b = [e["t"] for e in log_of(f("r.log")) if e["ev"] == "batch"]
        r["relay_events_s"] = round((len(b) - 1) * 100 / (b[-1] - b[0]))
        W.log(json.dumps(r))
        res.append(r)
    save("cost", {"runs": res}, lab)


def order(lab):
    res = []
    for skip in (False, True):
        for rep in range(REPEATS):
            f = fresh(f"order_{skip}_{rep}")
            reset_dbs()
            make_topic()
            items = {f"s{i}": ("sender", dict(design="outbox", start=i * 10_000, end=i * 10_000 + 1000, users=20, seed=rep * 10 + i + 1,
                                              progress=f(f"p{i}"), log=f(f"s{i}.log"))) for i in range(4)}
            items.update({f"r{i}": ("relay", dict(batch=10, poll_s=0.005, skip=skip, log=f(f"r{i}.log"))) for i in range(2)})

            def done(ps):
                if any(ps[f"s{i}"].poll() is None for i in range(4)):
                    return False
                with pg() as c:
                    return c.execute("SELECT count(*) FROM outbox WHERE published_at IS NULL").fetchone()[0] == 0
            supervise(items, done, 200)
            got = read_topic()
            bad = 0
            for evs in got.values():
                last = {}
                for e in evs:
                    bad += e["message_id"] < last.get(e["user_id"], 0)
                    last[e["user_id"]] = max(e["message_id"], last.get(e["user_id"], 0))
            r = {"skip_locked": skip, "repeat": rep, **compare(got), "out_of_order_within_a_user": bad,
                 "batches": [sum(e["ev"] == "batch" for e in log_of(f(f"r{i}.log"))) for i in range(2)]}
            W.log(json.dumps(r))
            res.append(r)
    save("order", {"runs": res}, lab)


def replay(lab):
    res = []
    for rep in range(REPEATS):
        make_topic()
        p = Producer({"bootstrap.servers": BOOT, "acks": "all", "enable.idempotence": True, "linger.ms": 5, "partitioner": "murmur2_random"})
        for k in range(200_000):
            while True:
                try:
                    p.produce(TOPIC, key=str(k % 5000 + 1), value=json.dumps({"message_id": k, "user_id": k % 5000 + 1}))
                    break
                except BufferError:
                    p.poll(0.05)
        assert p.flush(60) == 0
        r = {"repeat": rep, "events": 200_000}
        for name in ("usage", "search"):
            c = Consumer({"bootstrap.servers": BOOT, "group.id": f"{name}-{rep}", "auto.offset.reset": "earliest", "enable.auto.commit": False})
            c.subscribe([TOPIC])
            seen, first, t0 = set(), None, time.time()
            while len(seen) < 200_000 and time.time() - t0 < 120:
                for m in c.consume(1000, 0.5):
                    if not m.error():
                        first = first or time.time()
                        seen.add((m.partition(), m.offset()))
            r[name] = {"read": len(seen), "s": round(time.time() - first, 2)}
            c.commit(asynchronous=False)
            r[name]["committed"] = sorted((x.partition, x.offset) for x in c.committed([TopicPartition(TOPIC, i) for i in range(PARTS)], timeout=10))
            r[name]["in_topic_after"] = sum(c.get_watermark_offsets(TopicPartition(TOPIC, i), timeout=10)[1]
                                            - c.get_watermark_offsets(TopicPartition(TOPIC, i), timeout=10)[0] for i in range(PARTS))
            c.close()
        W.log(json.dumps(r))
        res.append(r)
    save("replay", {"runs": res}, lab)


def keys(lab):
    seq = [1, 4, 1, 2, 7, 4, 1, 2, 2, 7, 4, 1]
    res = []
    for rep in range(REPEATS):
        make_topic()
        p = Producer({"bootstrap.servers": BOOT, "acks": "all", "enable.idempotence": True, "partitioner": "murmur2_random"})
        nth, sent = {}, []
        for i, u in enumerate(seq):
            nth[u] = nth.get(u, 0) + 1
            p.produce(TOPIC, key=str(u), value=json.dumps({"i": i, "user": u, "nth": nth[u]}),
                      on_delivery=lambda e, m, i=i, u=u: sent.append((i, u, m.partition(), m.offset())))
            p.flush(30)
        c = Consumer({"bootstrap.servers": BOOT, "group.id": f"keys-{rep}", "auto.offset.reset": "earliest", "enable.auto.commit": False})
        c.subscribe([TOPIC])
        got, t0 = [], time.time()
        while len(got) < len(seq) and time.time() - t0 < 60:
            m = c.poll(0.5)
            if m is not None and not m.error():
                e = json.loads(m.value())
                got.append((m.partition(), m.offset(), e["user"], e["nth"], e["i"]))
        c.close()
        res.append({"repeat": rep, "sent": sent, "read_partition_offset_user_nth_sentindex": got})
        W.log(json.dumps(res[-1]))
    save("keys", {"runs": res}, lab)


GROUP = {   # what happens to consumer 2 at 20 s; every consumer saves its offset before giving a partition up
    "killed": dict(conf={}, how="kill"),
    "killed_10s": dict(conf={"session.timeout.ms": 10000}, how="kill"),
    "stopped": dict(conf={}, how="term"),
    "killed_static_back_5s": dict(conf={}, static=True, how="kill", back=5),
}


def steady(topic, rate, dur):
    """A thread that produces `rate` events a second for `dur` seconds, keyed by 1,000 users in turn."""
    import threading
    st = {"sent": 0, "errors": 0}

    def run():
        p = Producer({"bootstrap.servers": BOOT, "acks": "all", "enable.idempotence": True, "linger.ms": 1, "partitioner": "murmur2_random"})
        t0 = time.time()
        for k in range(int(rate * dur)):
            while (d := t0 + k / rate - time.time()) > 0:          # poll returns early when an answer comes in
                p.poll(d)
            p.produce(topic, key=str(k % 1000 + 1), value=f"{k},{time.time():.6f}",
                      on_delivery=lambda e, m: st.__setitem__("errors", st["errors"] + bool(e)))
            st["sent"] += 1
        st["left"] = p.flush(60)
    th = threading.Thread(target=run, daemon=True)
    return th, st


def all_read(f, names, n):
    ks = set()
    for x in names:
        ks |= {e["k"] for e in log_of(f(x + ".log")) if e["ev"] == "msg"}
    return len(ks) >= n


def group_result(f, name, rep, t0, t_ev, sent, dur):
    """One repeat of the group run, from the consumers' logs: the silence of the partitions consumer 2 held when it went."""
    held = set()
    for e in log_of(f("c2.log")):
        if e["t"] <= t_ev and e["ev"] in ("assign", "revoke"):
            held = held | set(e["parts"]) if e["ev"] == "assign" else held - set(e["parts"])
    ms = [e for c in ("c1", "c2", "c3") for e in log_of(f(c + ".log")) if e["ev"] == "msg"]
    seen = {}
    for e in sorted(ms, key=lambda e: e["t"]):
        seen.setdefault(e["k"], e)
    bins = {"dead": {}, "others": {}}
    for e in seen.values():
        b, mine = int(e["sent"] - t0), "dead" if e["p"] in held else "others"
        bins[mine][b] = max(bins[mine].get(b, 0), e["t"] - e["sent"])
    worst = lambda k: round(max(x for b, x in bins[k].items() if b >= 15), 3)
    # the longest silence: from the last event read before the stop to the first read after it, on each partition it held
    gap = 0
    for p in held:
        tt = sorted(e["t"] for e in ms if e["p"] == p)
        gap = max([gap] + [b - a for a, b in zip(tt, tt[1:]) if b > t_ev - 1])
    late = [e for e in seen.values() if e["p"] in held and e["t"] - e["sent"] > 1]
    # the rebalance's rhythm: from the group's settling (one partition each) to the takeover; a multiple of the heartbeat interval
    asg = sorted(e["t"] for c in ("c1", "c3") for e in log_of(f(c + ".log")) if e["ev"] == "assign")
    over = [t for t in asg if t > t_ev]
    takeover = round(over[0] - max(t for t in asg if t <= t_ev), 2) if over else None
    return {"variant": name, "repeat": rep, "sent": sent, "read": len(ms), "duplicates": len(ms) - len(seen),
            "missing": sent - len(seen), "partition": sorted(held), "stop_at_s": round(t_ev - t0, 2), "takeover_after_settling_s": takeover, "gap_s": round(gap, 2),
            "worst_delay_s": worst("dead"), "worst_delay_others_s": worst("others"), "events_late_over_1s": len(late),
            "caught_up_after_s": round(max((e["t"] for e in late), default=t_ev) - t_ev, 2),
            "delay_by_second": {k: [round(bins[k].get(i, 0), 3) for i in range(dur)] for k in bins},
            "commit_failed": [e for c in ("c1", "c2", "c3") for e in log_of(f(c + ".log")) if e["ev"] == "commit_failed"]}


def group(lab):
    res = []
    for rep in range(REPEATS):
        for name, v in GROUP.items():
            f = fresh(f"group_{name}_{rep}")
            topic = f"g-{name}-{rep}"
            make_topic(topic)
            def start(c):
                conf = dict(v["conf"], **({"group.instance.id": c} if v.get("static") else {}))
                return proc("group", topic=topic, group=topic, conf=conf, commit_on_revoke=True, log=f(c + ".log"))
            ps = {c: start(c) for c in ("c1", "c2", "c3")}
            has = lambda c: sum((1 if e["ev"] == "assign" else -1) * len(e["parts"]) for e in log_of(f(c + ".log")) if e["ev"] in ("assign", "revoke"))
            W.wait_until(lambda: all(has(c) == 1 for c in ps), 60, 0.2, "one partition each")
            dur = 80 if name == "killed" else 45
            th, st = steady(topic, 300, dur)
            t0 = time.time()
            th.start()
            W.wait_until(lambda: time.time() - t0 >= 20, 25, 0.02)
            t_ev = time.time()
            ps["c2"].send_signal(signal.SIGKILL if v["how"] == "kill" else signal.SIGTERM)
            if v.get("back"):
                W.wait_until(lambda: time.time() - t_ev >= v["back"], 10, 0.02)
                ps["c2b"] = start("c2")
            th.join(200)
            W.wait_until(lambda: all_read(f, ("c1", "c2", "c3"), st["sent"]), 90, 0.5, "all read")
            for p in ps.values():
                if p.poll() is None:
                    p.send_signal(signal.SIGTERM)
            for p in ps.values():
                p.wait(20)
            r = group_result(f, name, rep, t0, t_ev, st["sent"], dur)
            W.log(json.dumps({k: x for k, x in r.items() if k != "delay_by_second"}))
            res.append(r)
    save("group", {"runs": res}, lab)


def join(lab):
    res = []
    for save_first in (False, True):
        for rep in range(REPEATS):
            f = fresh(f"join_{save_first}_{rep}")
            topic = f"j-{int(save_first)}-{rep}"
            make_topic(topic)
            start = lambda c: proc("group", topic=topic, group=topic, commit_on_revoke=save_first, log=f(c + ".log"))
            ps = {"c1": start("c1")}
            W.wait_until(lambda: any(e["ev"] == "assign" and e["parts"] for e in log_of(f("c1.log"))), 60, 0.1, "first")
            th, st = steady(topic, 300, 25)
            t0 = time.time()
            th.start()
            for c, at in (("c2", 5), ("c3", 12)):
                W.wait_until(lambda: time.time() - t0 >= at, 20, 0.02)
                ps[c] = start(c)
            th.join(100)
            W.wait_until(lambda: all_read(f, ps, st["sent"]), 60, 0.5, "all read")
            for p in ps.values():
                p.send_signal(signal.SIGTERM)
            for p in ps.values():
                p.wait(20)
            ls = {c: log_of(f(c + ".log")) for c in ps}
            ms = [e for l in ls.values() for e in l if e["ev"] == "msg"]
            ks = {e["k"] for e in ms}
            r = {"saves_before_giving_up": save_first, "repeat": rep, "sent": st["sent"], "duplicates": len(ms) - len(ks),
                 "missing": st["sent"] - len(ks), "worst_delay_s": round(max(e["t"] - e["sent"] for e in ms), 2),
                 "moves": [{"t": round(e["t"] - t0, 2), "c": c, "ev": e["ev"], "parts": e["parts"]} for c, l in ls.items() for e in l
                           if e["ev"] in ("assign", "revoke")],
                 "commit_failed": [dict(e, c=c) for c, l in ls.items() for e in l if e["ev"] == "commit_failed"]}
            W.log(json.dumps({k: x for k, x in r.items() if k != "moves"}))
            res.append(r)
    save("join", {"runs": res}, lab)


def saga(lab):
    res = []
    n = 1000
    for how in ("inline", "saga"):
        for rep in range(REPEATS):
            f = fresh(f"saga_{how}_{rep}")
            reset_dbs()
            with pg("usage_db") as c:
                c.execute("INSERT INTO accounts SELECT g, g %% 10 = 0, 1000 FROM generate_series(1, %s) g", (n,))
            if how == "saga":
                with pg() as c:
                    c.execute("INSERT INTO sagas (id, user_id) SELECT g, g FROM generate_series(1, %s) g", (n,))
                items = {f"w{i}": ("saga", dict(lease_s=1.0, crash={"saga": 0.05}, pause_p=0.01, seed=rep * 10 + i, log=f(f"w{i}.log"))) for i in range(4)}

                def done(ps):
                    with pg() as c:
                        return c.execute("SELECT count(*) FROM sagas WHERE step NOT IN ('done', 'refused')").fetchone()[0] == 0
                supervise(items, done, 300)
                logs = [e for i in range(4) for e in log_of(f(f"w{i}.log"))]
            else:
                supervise({"h": ("inline", dict(n=n, crash={"saga": 0.05}, progress=f("p"), seed=rep, log=f("h.log")))},
                          lambda ps: ps["h"].poll() == 0, 300)
                logs = log_of(f("h.log"))
            with pg("payments") as p, pg("usage_db") as u, pg("mail") as m:
                ch = {i: s for i, s in p.execute("SELECT saga_id, status FROM charges")}
                up = {i for (i,) in u.execute("SELECT user_id FROM accounts WHERE monthly_quota = 10000")}
                sent = {i for (i,) in m.execute("SELECT saga_id FROM emails")}
            paid = {i for i, s in ch.items() if s == "charged"}
            r = {"how": how, "repeat": rep, "upgrades": n, "suspended": n // 10, "crashes": sum(e["ev"] == "crash" for e in logs),
                 "pauses": sum(e["ev"] == "pause" for e in logs), "lost_claims": sum(e["ev"] == "lost_claim" for e in logs),
                 "complete": len(paid & up & sent), "refunded": sum(s == "refunded" for s in ch.values()),
                 "paid_not_upgraded": len(paid - up), "upgraded_no_receipt": len((paid & up) - sent), "upgraded_not_paid": len(up - paid),
                 "never_charged": n - len(ch)}
            W.log(json.dumps(r))
            res.append(r)
    save("saga", {"runs": res}, lab)


RUNS = {"dual": dual, "outbox": outbox, "cost": cost, "order": order, "replay": replay, "keys": keys, "group": group, "join": join, "saga": saga}
if __name__ == "__main__":
    os.sched_setaffinity(0, {4, 5, 6, 7})
    os.makedirs(BIG, exist_ok=True)
    with Both() as lab:
        for name in sys.argv[1:]:
            W.log("run", name)
            RUNS[name](lab)
