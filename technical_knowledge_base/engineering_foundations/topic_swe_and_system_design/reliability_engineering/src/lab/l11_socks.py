"""Runs inside the app's container (docker exec): once a second, what the app's open files are, and how many connections
the operating system has accepted for it that it has not taken yet. python l11_socks.py <seconds>"""
import json
import os
import sys
import time


def table():
    rows = []
    for f in ("/proc/1/net/tcp", "/proc/1/net/tcp6"):
        try:
            for line in open(f).read().splitlines()[1:]:
                x = line.split()
                rows.append((int(x[1].split(":")[1], 16), int(x[2].split(":")[1], 16), x[3], int(x[4].split(":")[1], 16), x[9]))
        except FileNotFoundError:
            pass
    return rows


t0 = time.time()
for s in range(int(sys.argv[1])):
    time.sleep(max(0, t0 + s - time.time()))
    mine = set()
    n = 0
    for fd in os.listdir("/proc/1/fd"):
        n += 1
        try:
            t = os.readlink("/proc/1/fd/" + fd)
        except OSError:
            continue
        if t.startswith("socket:["):
            mine.add(t[8:-1])
    r = {"files": n, "clients": 0, "model": 0, "db": 0, "left": 0, "queue": 0}
    for lport, rport, state, rxq, inode in table():
        if state == "0A" and lport == 8000:
            r["queue"] = rxq                              # connections waiting to be accepted
        elif inode in mine:
            r["clients" if lport == 8000 else "db" if rport in (15432, 5432) else "model"] += 1
            r["left"] += lport == 8000 and state == "08"      # the other side has closed: that user has gone
    print(json.dumps(r), flush=True)
