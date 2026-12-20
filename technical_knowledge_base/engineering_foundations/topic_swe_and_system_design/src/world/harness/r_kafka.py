"""Run (e): Kafka, three nodes (KRaft). What a consumer group does when a member crashes, dies silently, joins or
leaves, and what producers see when a partition's leader dies.

On the kafka stack (three apache/kafka:4.1.0 nodes, each broker and controller, 1 CPU and a 384 MiB heap each). Every
topic: 6 partitions, replication factor 3, min.insync.replicas 2. Messages are "<sequence number>,<produced unix time>",
keyed by the sequence number. Clients: confluent-kafka 2.11.1 (librdkafka) from the host; each consumer is its own
process (harness/kafka_consumer.py) committing offsets synchronously every 100 messages. Group protocol: "classic"
(the client's default) unless a variant says "consumer" (KIP-848, the broker-side protocol of Kafka 4). Per repeat (a
fresh cluster each time):
  produce    200,000 small messages as fast as possible: acks=all with idempotence, against acks=1
  crash      60,000 messages waiting; a consumer processes 1,050 of them and crashes (no commit, no leaving the
             group); a new consumer in the same group starts at once and reads to the end: duplicates, missing
             messages, and how long the new consumer waits for its first message
  group      a producer sends 500 messages a second for 70 s; consumer 1 starts at 0 s, consumer 2 joins at 6 s,
             consumer 3 at 12 s, and consumer 2 is killed (SIGKILL: no goodbye) at 20 s; then everything is drained.
             Five variants: eager (range assignor), cooperative (cooperative-sticky assignor), static (cooperative-sticky
             plus static membership, group.instance.id), static_restart (the same, consumer 2 restarted with its id 5 s
             after the kill), consumer_protocol (group.protocol=consumer). Measured: partitions revoked at each join,
             duplicates, missing messages, and the worst end-to-end delay (consumed minus produced time), which is the
             stall of the dead member's partitions
  leader     an idempotent acks=all producer sends 500 messages a second for 30 s; at 8 s the leader of partition 0
             is killed (docker kill): the longest wait for an acknowledgement, errors, and (consuming everything after)
             lost and duplicated messages
Three repeats. Output: runs/kafka.json."""
import json
import os
import signal
import subprocess
import sys
import threading
import time

from confluent_kafka import Consumer, Producer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

import world as W

REPEATS = int(os.environ.get("REPEATS", 3))
SMOKE = os.environ.get("SMOKE") == "1"  # one repeat, two variants, printed only: a quick test of the script
BOOT = "127.0.0.1:59091,127.0.0.1:59092,127.0.0.1:59093"
LOGS = os.path.join(W.BIG, "kafka")
PY = sys.executable
HERE = os.path.dirname(os.path.abspath(__file__))
VARIANTS = {
    "eager": {"partition.assignment.strategy": "range"},
    "cooperative": {"partition.assignment.strategy": "cooperative-sticky"},
    "static": {"partition.assignment.strategy": "cooperative-sticky", "static": True},
    "static_restart": {"partition.assignment.strategy": "cooperative-sticky", "static": True, "restart_after_s": 5},
    "consumer_protocol": {"group.protocol": "consumer"},
}


def admin():
    return AdminClient({"bootstrap.servers": BOOT})


def make_topic(name):
    a = admin()  # kept in a variable: a client garbage-collected before its future resolves fails with _DESTROY
    f = a.create_topics([NewTopic(name, 6, 3, config={"min.insync.replicas": "2"})])
    f[name].result(30)

    def ready():
        parts = a.list_topics(name, timeout=5).topics[name].partitions
        return len(parts) == 6 and all(p.leader >= 0 for p in parts.values())
    W.wait_until(ready, 30, 0.2, "topic ready")


def produce_burst(topic, n, conf):
    p = Producer({"bootstrap.servers": BOOT, "linger.ms": 5, **conf})
    t = time.perf_counter()
    for k in range(n):
        while True:
            try:
                p.produce(topic, key=str(k), value=f"{k},{time.time():.6f}")
                break
            except BufferError:
                p.poll(0.05)
        if k % 1000 == 0:
            p.poll(0)
    p.flush(60)
    return n / (time.perf_counter() - t)


class Steady:
    """A producer thread: `rate` messages a second for `dur` seconds, idempotent acks=all, recording each ack time."""

    def __init__(self, topic, rate, dur):
        self.topic, self.rate, self.dur, self.acks, self.errors, self.sent = topic, rate, dur, [], 0, 0
        self.th = threading.Thread(target=self.run, daemon=True)

    def run(self):
        p = Producer({"bootstrap.servers": BOOT, "acks": "all", "enable.idempotence": True, "linger.ms": 1})

        def cb(err, msg, t_send):
            if err:
                self.errors += 1
            else:
                self.acks.append((t_send, time.time(), msg.partition(), int(msg.key())))
        t0 = time.time()
        k = 0
        while True:
            due = t0 + k / self.rate
            if due - t0 > self.dur:
                break
            d = due - time.time()
            if d > 0:
                p.poll(d)
            ts = time.time()
            p.produce(self.topic, key=str(k), value=f"{k},{ts:.6f}", on_delivery=lambda e, m, ts=ts: cb(e, m, ts))
            k += 1
            p.poll(0)
        self.sent = k
        p.flush(120)


def consumer(topic, group, log, cfg, crash_after=0, name=None):
    cfg = dict(cfg)
    restart = cfg.pop("restart_after_s", None)
    if cfg.pop("static", False):
        cfg["group.instance.id"] = name
    args = [PY, os.path.join(HERE, "kafka_consumer.py"), topic, group, log, json.dumps(cfg)] + ([str(crash_after)] if crash_after else [])
    return subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=open(log + ".err", "a"))


def clean(paths):
    for p in paths:
        for f in (p, p + ".err"):
            if os.path.exists(f):
                os.remove(f)


def read_logs(paths):
    msgs, events = [], []
    for name, p in paths.items():
        for line in open(p):
            parts = line.split()
            t, kind = float(parts[0]), parts[1]
            if kind == "msg":
                msgs.append((t, int(parts[2]), int(parts[3]), int(parts[4]), float(parts[5]), name))
            elif kind in ("assign", "revoke"):
                events.append((t, name, kind, [int(x) for x in parts[2].split(",")] if len(parts) > 2 else []))
            elif kind in ("start", "commit_failed", "closed"):
                events.append((t, name, kind, []))
    return msgs, sorted(events)


def count(msgs, expected):
    seqs = [m[3] for m in msgs]
    uniq = set(seqs)
    return {"consumed": len(seqs), "unique": len(uniq), "duplicates": len(seqs) - len(uniq),
            "missing": len(set(range(expected)) - uniq)}


def stop(procs):
    for p in procs:
        if p.poll() is None:
            p.send_signal(signal.SIGINT)
    for p in procs:
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()


def wait_consumed(paths, expected, timeout):
    def done():
        msgs, _ = read_logs({k: v for k, v in paths.items() if os.path.exists(v)})
        return len({m[3] for m in msgs}) >= expected
    try:
        W.wait_until(done, timeout, 0.5, "all consumed")
        return True
    except TimeoutError:
        return False


def crash_scenario(rep):
    topic, group = f"crash-{rep}", f"crash-{rep}"
    make_topic(topic)
    produce_burst(topic, 60_000, {"acks": "all", "enable.idempotence": True})
    a, b = os.path.join(LOGS, f"crash{rep}_a.log"), os.path.join(LOGS, f"crash{rep}_b.log")
    clean([a, b])
    pa = consumer(topic, group, a, {}, crash_after=1050)
    pa.wait(120)
    t_b = time.time()
    pb = consumer(topic, group, b, {})
    ok = wait_consumed({"a": a, "b": b}, 60_000, 150)
    stop([pb])
    msgs, events = read_logs({"a": a, "b": b})
    first_b = min(m[0] for m in msgs if m[5] == "b")
    return {"messages": 60_000, "crash_after": 1050, "commit_every": 100, "drained": ok, **count(msgs, 60_000),
            "new_consumer_first_message_s": round(first_b - t_b, 2), "crashed_exit_code": pa.returncode}


def group_scenario(variant, cfg, rep):
    topic, group = f"g-{variant}-{rep}", f"g-{variant}-{rep}"
    make_topic(topic)
    paths = {n: os.path.join(LOGS, f"{variant}{rep}_{n}.log") for n in ("c1", "c2", "c3")}
    clean(paths.values())
    prod = Steady(topic, 500, 70)
    t0 = time.time()
    prod.th.start()
    procs = {"c1": consumer(topic, group, paths["c1"], cfg, name="c1")}
    W.wait_until(lambda: time.time() - t0 >= 6, 10, 0.05)
    procs["c2"] = consumer(topic, group, paths["c2"], cfg, name="c2")
    W.wait_until(lambda: time.time() - t0 >= 12, 10, 0.05)
    procs["c3"] = consumer(topic, group, paths["c3"], cfg, name="c3")
    W.wait_until(lambda: time.time() - t0 >= 20, 10, 0.05)
    procs["c2"].kill()
    t_kill = time.time()
    procs["c2"].wait()
    if cfg.get("restart_after_s"):
        W.wait_until(lambda: time.time() - t_kill >= cfg["restart_after_s"], 10, 0.05)
        procs["c2b"] = consumer(topic, group, paths["c2"], cfg, name="c2")
    prod.th.join(200)
    ok = wait_consumed(paths, prod.sent, 90)
    stop([p for k, p in procs.items() if k != "c2"])
    msgs, events = read_logs(paths)
    e2e = [m[0] - m[4] for m in msgs]
    after_kill = [m for m in msgs if m[4] >= t_kill - 1]
    revoked = [{"t": round(e[0] - t0, 2), "consumer": e[1], "partitions": e[3]} for e in events if e[2] == "revoke" and e[3]]
    joins = {"c2_join": 6, "c3_join": 12}
    revoked_at_join = {k: sum(len(r["partitions"]) for r in revoked if s <= r["t"] < s + 5) for k, s in joins.items()}
    return {"variant": variant, "config": cfg, "sent": prod.sent, "produce_errors": prod.errors, "drained": ok,
            **count(msgs, prod.sent), "revoked_at_join": revoked_at_join, "revocations": revoked[:30],
            "timeline": [{"t": round(e[0] - t0, 2), "consumer": e[1], "event": e[2], "partitions": e[3]} for e in events][:60],
            "commit_failures": sum(e[2] == "commit_failed" for e in events),
            "e2e_ms": W.summarize([x * 1000 for x in e2e]),
            "worst_delay_after_kill_s": round(max(m[0] - m[4] for m in after_kill), 2) if after_kill else None,
            "kill_at_s": round(t_kill - t0, 2)}


def leader_scenario(lab, rep):
    topic = f"lead-{rep}"
    make_topic(topic)
    md = admin().list_topics(topic, timeout=10).topics[topic].partitions[0]
    old = md.leader
    prod = Steady(topic, 500, 30)
    t0 = time.time()
    prod.th.start()
    W.wait_until(lambda: time.time() - t0 >= 8, 10, 0.05)
    W.docker(f"kill {lab.container(f'k{old}')}")
    t_kill = time.time()
    prod.th.join(200)
    acks = sorted(prod.acks, key=lambda a: a[1])
    wait = [a[1] - a[0] for a in acks]
    p0 = [a for a in acks if a[2] == 0]
    gap0 = max(b[1] - a[1] for a, b in zip(p0, p0[1:])) if len(p0) > 1 else None
    new = admin().list_topics(topic, timeout=10).topics[topic].partitions[0]
    c = Consumer({"bootstrap.servers": BOOT, "group.id": f"check-{rep}", "auto.offset.reset": "earliest", "enable.auto.commit": False})
    c.assign([TopicPartition(topic, p) for p in range(6)])
    seqs = []
    t = time.time()
    while time.time() - t < 60 and len(set(seqs)) < len(prod.acks):
        m = c.poll(0.5)
        if m is not None and not m.error():
            seqs.append(int(m.value().decode().split(",")[0]))
    c.close()
    return {"old_leader": f"broker {old}", "new_leader": f"broker {new.leader}", "new_isr": [f"broker {b}" for b in new.isrs],
            "killed_at_s": round(t_kill - t0, 2), "sent": prod.sent, "acked": len(prod.acks), "errors": prod.errors,
            "ack_wait_ms": W.summarize([w * 1000 for w in wait]), "partition0_longest_ack_gap_s": round(gap0, 2) if gap0 else None,
            "consumed": len(seqs), "unique": len(set(seqs)), "duplicates": len(seqs) - len(set(seqs)),
            "acked_but_missing": len({a[3] for a in prod.acks} - set(seqs))}


def main():
    W.pin_client()
    os.makedirs(LOGS, exist_ok=True)
    reps, env = [], None
    for rep in range(REPEATS):
        W.log("repeat", rep)
        r = {}
        with W.Lab("kafka") as lab:
            env = env or lab.env
            make_topic(f"bench-{rep}")
            r["produce"] = {"acks_all_idempotent_msgs_s": round(produce_burst(f"bench-{rep}", 200_000, {"acks": "all", "enable.idempotence": True})),
                            "acks_1_msgs_s": round(produce_burst(f"bench-{rep}", 200_000, {"acks": "1"}))}
            W.log("produce", r["produce"])
            r["crash"] = crash_scenario(rep)
            W.log("crash", json.dumps(r["crash"]))
            r["group"] = {}
            for v, cfg in VARIANTS.items():
                if SMOKE and v not in ("eager", "static_restart"):
                    continue
                try:
                    r["group"][v] = group_scenario(v, cfg, rep)
                except Exception as e:
                    r["group"][v] = {"variant": v, "error": f"{type(e).__name__}: {e}"[:300]}
                W.log(v, json.dumps({k: r["group"][v].get(k) for k in ("duplicates", "missing", "revoked_at_join", "worst_delay_after_kill_s", "error")}))
            r["leader"] = leader_scenario(lab, rep)
            W.log("leader", json.dumps(r["leader"]))
        reps.append(r)
    pick = lambda f: W.med_spread([f(r) for r in reps])
    summary = {"produce_acks_all_msgs_s": pick(lambda r: r["produce"]["acks_all_idempotent_msgs_s"]),
               "produce_acks_1_msgs_s": pick(lambda r: r["produce"]["acks_1_msgs_s"]),
               "crash_duplicates": pick(lambda r: r["crash"]["duplicates"]), "crash_missing": pick(lambda r: r["crash"]["missing"]),
               "crash_first_message_s": pick(lambda r: r["crash"]["new_consumer_first_message_s"]),
               "leader_partition0_gap_s": pick(lambda r: r["leader"]["partition0_longest_ack_gap_s"]),
               "leader_ack_wait_max_ms": pick(lambda r: r["leader"]["ack_wait_ms"]["max"]),
               "leader_lost": pick(lambda r: r["leader"]["acked_but_missing"]),
               "leader_duplicates": pick(lambda r: r["leader"]["duplicates"]),
               "leader_errors": pick(lambda r: r["leader"]["errors"])}
    if SMOKE:
        print(json.dumps(reps)[:4000])
        return
    for v in VARIANTS:
        ok = [r for r in reps if "error" not in r["group"][v]]
        if not ok:
            summary[f"{v}_error"] = reps[0]["group"][v]["error"]
            continue
        summary[f"{v}_duplicates"] = W.med_spread([r["group"][v]["duplicates"] for r in ok])
        summary[f"{v}_missing"] = W.med_spread([r["group"][v]["missing"] for r in ok])
        summary[f"{v}_worst_delay_s"] = W.med_spread([r["group"][v]["worst_delay_after_kill_s"] for r in ok])
        summary[f"{v}_revoked_c2_join"] = W.med_spread([r["group"][v]["revoked_at_join"]["c2_join"] for r in ok])
        summary[f"{v}_revoked_c3_join"] = W.med_spread([r["group"][v]["revoked_at_join"]["c3_join"] for r in ok])
    W.write_run("kafka", {"setup": __doc__, "env": env, "repeats": reps, "summary": summary,
                          "client": {"confluent_kafka": __import__("confluent_kafka").version(),
                                     "librdkafka": __import__("confluent_kafka").libversion()}})


if __name__ == "__main__":
    main()
