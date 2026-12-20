"""Run (h): etcd, three nodes running Raft. How long a new leader takes when the leader dies, and what a node cut off
from the majority does with writes and reads.

On the etcd stack (three etcd v3.6.5 nodes, e1 to e3, 0.5 CPU each; heartbeat 100 ms, election timeout 1,000 ms). The
host talks to each node's HTTP gateway (127.0.0.1:52371 to 52373); a node cut off the network is driven with etcdctl
inside its own container. Per repeat (a fresh cluster each time):
  kill       find the leader, kill its container (docker kill), then poll the two survivors every 20 ms: the time until
             one of them reports a new leader, and until a write (put) through a survivor first succeeds
  partition  find the leader of a fresh cluster, cut it off the network (docker network disconnect). On the majority
             side: time until a new leader, and until a write succeeds. On the cut-off node: a write, a linearizable read
             and a serializable read, each with a 3 s timeout. Then reconnect, wait for the node to be healthy, and read
             the key there again
Three repeats. Output: runs/etcd.json."""
import base64
import json
import time

import httpx

import world as W

REPEATS = 3
PORTS = {"e1": 52371, "e2": 52372, "e3": 52373}
b64 = lambda s: base64.b64encode(s.encode()).decode()


def status(node, timeout=0.3):
    r = httpx.post(f"http://127.0.0.1:{PORTS[node]}/v3/maintenance/status", json={}, timeout=timeout).json()
    return {"id": r["header"]["member_id"], "leader": r.get("leader"), "term": int(r["header"].get("raft_term", 0))}


def put(node, key, val, timeout=0.5):
    r = httpx.post(f"http://127.0.0.1:{PORTS[node]}/v3/kv/put", json={"key": b64(key), "value": b64(val)}, timeout=timeout)
    return r.status_code == 200 and "error" not in r.json()


def leader():
    ids = {n: status(n) for n in PORTS}
    lead = next(n for n, s in ids.items() if s["id"] == s["leader"])
    return lead, ids


def wait_new_leader(survivors, old_id, t0, timeout=15.0):
    out = {}
    while time.perf_counter() - t0 < timeout:
        for n in survivors:
            try:
                s = status(n, 0.2)
                if s["leader"] and s["leader"] != old_id and "leader_s" not in out:
                    out.update(leader_s=round(time.perf_counter() - t0, 3), new_leader_id=s["leader"], term=s["term"])
            except Exception:
                pass
        if "leader_s" in out and "write_s" not in out:
            try:
                if put(survivors[0], "after", "from-majority"):
                    out["write_s"] = round(time.perf_counter() - t0, 3)
            except Exception:
                pass
        if "write_s" in out:
            return out
        time.sleep(0.02)
    raise TimeoutError("no new leader")


def ctl(lab, node, args, timeout_s=3):
    c = lab.container(node)
    r = W.sh("sg docker -c " + __import__("shlex").quote(
        f"docker exec {c} etcdctl --endpoints=http://127.0.0.1:2379 --command-timeout={timeout_s}s {args}"), check=False, timeout=30)
    return r.strip()


def ctl_rc(lab, node, args, timeout_s=3):
    import shlex
    import subprocess
    c = lab.container(node)
    p = subprocess.run("sg docker -c " + shlex.quote(
        f"docker exec {c} etcdctl --endpoints=http://127.0.0.1:2379 --command-timeout={timeout_s}s {args}"),
        shell=True, capture_output=True, text=True, timeout=30)
    return p.returncode, (p.stdout + p.stderr).strip()[-200:]


def main():
    W.pin_client()
    reps, env = [], None
    for rep in range(REPEATS):
        W.log("repeat", rep)
        r = {}
        with W.Lab("etcd") as lab:
            env = env or lab.env
            W.wait_until(lambda: leader(), 20, 0.1, "a leader")
            lead, ids = leader()
            put(lead, "k", "v1")
            t0 = time.perf_counter()
            W.docker(f"kill {lab.container(lead)}")
            r["kill"] = {"old_leader": lead, **wait_new_leader([n for n in PORTS if n != lead], ids[lead]["id"], t0)}
            W.log("kill", json.dumps(r["kill"]))
        with W.Lab("etcd") as lab:
            W.wait_until(lambda: leader(), 20, 0.1, "a leader")
            lead, ids = leader()
            assert put(lead, "k", "v1")
            survivors = [n for n in PORTS if n != lead]
            t0 = time.perf_counter()
            W.docker(f"network disconnect swe-world-etcd_default {lab.container(lead)}")
            maj = wait_new_leader(survivors, ids[lead]["id"], t0)
            put(survivors[0], "k", "from-majority")
            rc_w, out_w = ctl_rc(lab, lead, "put k from-minority")
            rc_l, out_l = ctl_rc(lab, lead, "get k --print-value-only")
            rc_s, out_s = ctl_rc(lab, lead, "get k --print-value-only --consistency=s")
            W.docker(f"network connect swe-world-etcd_default {lab.container(lead)}")
            t1 = time.perf_counter()
            W.wait_until(lambda: ctl_rc(lab, lead, "endpoint health", 2)[0] == 0, 30, 0.2, "the old leader healthy")
            healthy_s = time.perf_counter() - t1
            rc_a, out_a = ctl_rc(lab, lead, "get k --print-value-only")
            r["partition"] = {"old_leader": lead, "majority": maj,
                              "minority_write": {"ok": rc_w == 0, "output": out_w},
                              "minority_linearizable_read": {"ok": rc_l == 0, "output": out_l},
                              "minority_serializable_read": {"ok": rc_s == 0, "value": out_s},
                              "healed_healthy_after_s": round(healthy_s, 2),
                              "healed_read": {"ok": rc_a == 0, "value": out_a}}
            W.log("partition", json.dumps(r["partition"]))
        reps.append(r)
    pick = lambda f: W.med_spread([f(r) for r in reps])
    summary = {"kill_new_leader_s": pick(lambda r: r["kill"]["leader_s"]), "kill_first_write_s": pick(lambda r: r["kill"]["write_s"]),
               "partition_new_leader_s": pick(lambda r: r["partition"]["majority"]["leader_s"]),
               "partition_first_write_s": pick(lambda r: r["partition"]["majority"]["write_s"]),
               "minority_write_refused": [not r["partition"]["minority_write"]["ok"] for r in reps],
               "minority_linearizable_read_refused": [not r["partition"]["minority_linearizable_read"]["ok"] for r in reps],
               "minority_serializable_read_value": [r["partition"]["minority_serializable_read"]["value"] for r in reps],
               "healed_read_value": [r["partition"]["healed_read"]["value"] for r in reps]}
    W.write_run("etcd", {"setup": __doc__, "env": env, "repeats": reps, "summary": summary})


if __name__ == "__main__":
    main()
