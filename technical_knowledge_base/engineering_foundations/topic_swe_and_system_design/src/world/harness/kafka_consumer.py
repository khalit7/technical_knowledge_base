"""One consumer of a Kafka consumer group, run as its own process so the harness can crash or kill it.
  python kafka_consumer.py <topic> <group> <log file> <config json> [crash_after]
Processes each message (records it), commits offsets synchronously every 100 messages (at-least-once: a crash between
two commits replays what was processed since the last one). Logs one line per event to the log file:
  <unix time> start | assign <partitions> | revoke <partitions> | commit_failed <error> | msg <partition> <offset> <seq> <produced unix time>"""
import json
import os
import sys
import time

from confluent_kafka import Consumer, KafkaException

topic, group, path, cfg = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
crash_after = int(sys.argv[5]) if len(sys.argv) > 5 else 0
out = open(path, "a", buffering=1)
w = lambda s: out.write(f"{time.time():.6f} {s}\n")


def on_assign(c, parts):
    w("assign " + ",".join(str(p.partition) for p in parts))


def on_revoke(c, parts):
    w("revoke " + ",".join(str(p.partition) for p in parts))


conf = {"bootstrap.servers": "127.0.0.1:59091,127.0.0.1:59092,127.0.0.1:59093", "group.id": group,
        "enable.auto.commit": False, "auto.offset.reset": "earliest", **cfg}
c = Consumer(conf)
c.subscribe([topic], on_assign=on_assign, on_revoke=on_revoke)
w("start " + json.dumps(cfg))
n = 0
try:
    while True:
        m = c.poll(0.2)
        if m is None or m.error():
            continue
        seq, ts = m.value().decode().split(",")
        w(f"msg {m.partition()} {m.offset()} {seq} {ts}")
        n += 1
        if crash_after and n == crash_after:
            out.flush()
            os._exit(1)          # a crash: no commit, no leaving the group
        if n % 100 == 0:
            try:
                c.commit(asynchronous=False)
            except KafkaException as e:   # e.g. a rebalance in progress: the commit is refused, the messages will be
                w("commit_failed " + e.args[0].name())   # read again by whoever owns the partition next

except KeyboardInterrupt:
    pass
finally:
    try:
        c.commit(asynchronous=False)   # a clean shutdown (SIGINT): commit what was processed, then leave the group
    except Exception:
        pass
    c.close()
    w("closed")
