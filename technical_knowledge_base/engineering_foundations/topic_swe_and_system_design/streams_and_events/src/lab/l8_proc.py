"""One process of lesson 8's runs, started (and killed or restarted) by l8_runs.py: sender, relay, usage consumer, group
consumer, saga worker, naive upgrade handler. Usage: python l8_proc.py <role> <config json>. Crashes are SIGKILL sent by
the process to itself at a point named in l8_code.py, with a probability, or at chosen events."""
import json
import os
import random
import signal
import sys
import time

import psycopg
from confluent_kafka import Consumer, KafkaException, Producer

import l8_code as C

role, cfg = sys.argv[1], json.loads(sys.argv[2])
rng = random.Random(cfg.get("seed", 1) * 1_000_003 + os.getpid())
BOOT = "127.0.0.1:59091,127.0.0.1:59092,127.0.0.1:59093"
DSN = "postgresql://app:app@127.0.0.1:55432/"
out = open(cfg["log"], "a", buffering=1) if cfg.get("log") else None


def note(**k):
    out.write(json.dumps({"t": round(time.time(), 6), **k}) + "\n")


def crasher(points):
    """points: {where: probability}. Returns the crash hook."""
    def crash(where):
        if rng.random() < points.get(where, 0):
            note(ev="crash", where=where)
            os.kill(os.getpid(), signal.SIGKILL)
    return crash


def db(name, autocommit=True):
    return psycopg.connect(DSN + name, autocommit=autocommit)


def producer():
    # murmur2_random: the Java client's partitioner for keyed messages (this client's own default is a CRC32 hash)
    return Producer({"bootstrap.servers": BOOT, "acks": "all", "enable.idempotence": True, "linger.ms": 0,
                     "partitioner": "murmur2_random"})


def sender():
    """Handle requests cfg[start..end): one message each. A crash loses only the request in hand; the next one is new."""
    conn, p = db("app"), producer()
    crash = crasher(cfg.get("crash", {}))
    users = cfg.get("users", 200)
    k = int(open(cfg["progress"]).read()) if os.path.exists(cfg["progress"]) else cfg["start"]
    t0 = time.time()
    n0 = k
    while k < cfg["end"]:
        open(cfg["progress"], "w").write(str(k + 1))              # taken: a crashed request is not retried
        u = random.Random(cfg["seed"] * 7919 + k).randint(1, users)
        args = (u, (u - 1) * 10 + 1, f"message {k}")
        if cfg.get("rate"):
            d = t0 + (k - n0) / cfg["rate"] - time.time()
            if d > 0:
                time.sleep(d)
        t = time.perf_counter()
        if cfg["design"] == "commit_first":
            C.send_commit_first(conn, p, *args, crash=crash)
        elif cfg["design"] == "publish_first":
            C.send_publish_first(conn, p, *args, crash=crash)
        elif cfg["design"] == "outbox":
            C.send_outbox(conn, *args, crash=crash, extra={"sent_at": time.time()} if cfg.get("stamp") else None)
        elif cfg["design"] == "message_only":
            with conn.transaction(), conn.cursor() as cur:
                C.store_message(cur, *args)
        if cfg.get("time"):
            note(ev="sent", ms=round((time.perf_counter() - t) * 1000, 4))
        k += 1
    note(ev="end")


def relay():
    conn, p = db("app"), producer()
    crash = crasher(cfg.get("crash", {}))
    note(ev="start")
    stop = []
    signal.signal(signal.SIGTERM, lambda *a: stop.append(1))
    lock = C.RELAY_READ + (" SKIP LOCKED" if cfg.get("skip") else "")
    while not stop:
        n = C.relay_once(conn, p, cfg["batch"], crash, lock)
        if n:
            note(ev="batch", n=n)
        else:
            time.sleep(cfg.get("poll_s", 0.05))


def usage():
    """The usage service: a consumer of the topic with its own database. Static membership, so its restart is immediate."""
    conn = db("usage_db")
    crash = crasher(cfg.get("crash", {}))
    c = Consumer({"bootstrap.servers": BOOT, "group.id": cfg["group"], "group.instance.id": "usage-1",
                  "enable.auto.commit": False, "auto.offset.reset": "earliest"})
    c.subscribe([C.EVENT_TOPIC])
    stop = []
    signal.signal(signal.SIGTERM, lambda *a: stop.append(1))
    note(ev="start")
    unsaved = 0
    while not stop:
        m = c.poll(0.2)
        if m is not None and not m.error():
            event = json.loads(m.value())
            new = C.count_event(conn, event, crash, naive=True)
            note(ev="event", p=m.partition(), o=m.offset(), mid=event["message_id"], new=new,
                 delay=round(time.time() - event["sent_at"], 5) if "sent_at" in event else None)
            unsaved += 1
            crash("before_offset")
        if unsaved == cfg.get("save_every", 20) or (unsaved and m is None):    # every 20 events, and when there is nothing to read
            c.commit(asynchronous=False)
            unsaved = 0
    c.close()


def group():
    """A consumer of a group (section 4): records each event, commits its place every 100 events."""
    conf = {"bootstrap.servers": BOOT, "group.id": cfg["group"], "enable.auto.commit": False, "auto.offset.reset": "earliest",
            "partition.assignment.strategy": "cooperative-sticky", **cfg.get("conf", {})}
    c = Consumer(conf)

    def commit(why):
        try:
            c.commit(asynchronous=False)
        except KafkaException as e:
            if e.args[0].name() != "_NO_OFFSET":
                note(ev="commit_failed", why=why, err=e.args[0].name())

    def on_revoke(cons, parts):
        if cfg.get("commit_on_revoke"):
            commit("revoke")
        note(ev="revoke", parts=[p.partition for p in parts])
    stop = []
    signal.signal(signal.SIGTERM, lambda *a: stop.append(1))
    c.subscribe([cfg["topic"]], on_assign=lambda cc, ps: note(ev="assign", parts=[p.partition for p in ps]), on_revoke=on_revoke)
    note(ev="start")
    n = 0
    while not stop:
        m = c.poll(0.1)
        if m is None or m.error():
            continue
        seq, ts = m.value().decode().split(",")
        note(ev="msg", p=m.partition(), o=m.offset(), k=int(seq), sent=float(ts))
        n += 1
        if n % 100 == 0:
            commit("every 100")
    commit("shutdown")
    c.close()                                                      # leaves the group: the others take over at once
    note(ev="closed")


def saga():
    app = db("app")
    steps = services()
    crash = crasher(cfg.get("crash", {}))
    idle = 0
    while idle < cfg.get("idle_max", 60):
        s = app.execute(C.CLAIM_SAGA, (cfg["lease_s"],)).fetchone()
        if s is None:
            idle += 1
            time.sleep(0.1)
            continue
        idle = 0
        if cfg.get("pause_p") and rng.random() < cfg["pause_p"]:   # a frozen worker: wakes after its lease has gone
            note(ev="pause", saga=s[0])
            time.sleep(cfg["lease_s"] * 2)
        r = C.run_saga(app, steps, s, crash)
        note(ev="finished" if r else "lost_claim", saga=s[0], step=r)
    note(ev="end")


def services():
    pay, use, mail = db("payments"), db("usage_db"), db("mail")
    return {"charge": lambda i, u: C.charge(pay, i, u), "raise_quota": lambda i, u: C.raise_quota(use, i, u),
            "refund": lambda i, u: C.refund(pay, i, u), "send_receipt": lambda i, u: C.send_receipt(mail, i, u)}


def upgrade_inline():
    """No saga: a request handler calls the three services one after the other; a crash leaves the upgrade where it was."""
    steps = services()
    crash = crasher(cfg.get("crash", {}))
    k = int(open(cfg["progress"]).read()) if os.path.exists(cfg["progress"]) else 1
    while k <= cfg["n"]:
        open(cfg["progress"], "w").write(str(k + 1))
        step = "charge"
        while step not in ("done", "refused"):
            step = steps[step](k, k)
            crash("saga")
        k += 1
    note(ev="end")


{"sender": sender, "relay": relay, "usage": usage, "group": group, "saga": saga, "inline": upgrade_inline}[role]()
