"""Lesson 10's runs. python -B l10_runs.py clock | cost | majority | stopped | fence | delete | restart | size   (one or several names)
clock     this desktop's own clock against its time server (timedatectl): offset, and the drift the kernel corrects for
majority  three etcd nodes: kill the leader 10 times (restarted each time) and time the next leader and the first write;
          then kill two of three; and, on a cluster of two nodes, kill one: does anybody accept a write within 10 s?
stopped   the two cases without a majority, three more times each
cost      one client, 2,000 writes one after the other, on three etcd nodes; reads that ask the majority against local reads
fence     two coordinators, a lock in etcd with a lease, the first one frozen after its last check; 10 times with a plain
          UPDATE of the shard map and 10 times with a fencing token that the map and every machine check
delete    the first one frozen after its write to the map, before it deletes the old copy, while the second moves the group
          back to where it came from; 10 times with the token checked by the map only, 10 times by every machine too
restart   the first one killed after its write to the map; the second has the same job (10 times, every store checks)
size      Postgres disk space for 100,000 exchanges (a question of 100 characters, a reply of 1,024)
Everything in Docker on the CPU, under the machine's docker lock (OWNER=swe-l10). Results: ../runs/l10_<name>.json."""
import asyncio, json, os, platform, random, re, signal, string, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "..", "runs")
os.environ.setdefault("OWNER", "swe-l10")
sys.path.insert(0, os.path.join(HERE, "../../../src/world/harness"))
import world as W            # noqa: E402  (the course world's docker, lock and statistics helpers)
import asyncpg, httpx        # noqa: E402
PORTS = {"e1": 52471, "e2": 52472, "e3": 52473}
PY = sys.executable
cl = httpx.Client(timeout=0.5)


class Stack:
    def __init__(self, f, services=""):
        self.f, self.s, self.p = f, services, "swe-l10-" + f
    def dc(self, a, check=True):
        return W.docker(f"compose -p {self.p} -f {HERE}/{self.f}.yaml {a}", check)
    def __enter__(self):
        W.lock("acquire", 3000)
        try:
            self.dc("down -v --remove-orphans", False); self.dc(f"up -d --wait --wait-timeout 120 {self.s}")
        except BaseException:
            self.__exit__(); raise
        W.log("stack up", self.f); return self
    def __exit__(self, *a):
        self.dc("down -v --remove-orphans", False); W.lock("release")
    def c(self, svc):
        return f"{self.p}-{svc}-1"


def save(name, d):
    d = {"setup": __doc__, "date": time.strftime("%Y-%m-%d"), "machine": {"cpu": "AMD Ryzen 9 9950X", "kernel": platform.release()}, **d}
    json.dump(d, open(f"{RUNS}/l10_{name}.json", "w"), indent=1); W.log("saved", name)


def post(n, path, body, timeout=0.5):
    return cl.post(f"http://127.0.0.1:{PORTS[n]}/v3/{path}", json=body, timeout=timeout)


def status(n):
    try:
        j = post(n, "maintenance/status", {}, 0.3).json(); return int(j["header"]["member_id"]), int(j.get("leader", 0)), int(j.get("raftTerm", 0))
    except Exception:
        return None


import base64
b64 = lambda s: base64.b64encode(s.encode()).decode()


def put(n, k, v, timeout=0.5):
    try:
        r = post(n, "kv/put", {"key": b64(k), "value": b64(v)}, timeout); return r.status_code == 200 and "error" not in r.json()
    except Exception:
        return False


def leader(nodes):
    for n in nodes:
        s = status(n)
        if s and s[1] and s[0] == s[1]:
            return n


def clock():
    t = subprocess.run("timedatectl timesync-status", shell=True, capture_output=True, text=True).stdout
    g = lambda k: re.search(k + r":\s*(\S+)", t).group(1)
    ppm = float(g("Frequency").replace("ppm", ""))
    save("clock", {"offset": g("Offset"), "jitter": g("Jitter"), "drift_ppm": ppm, "drift_s_per_day": round(abs(ppm) * 1e-6 * 86400, 1),
                   "note": "offset: this clock against the time server at the last check; frequency: the rate correction the kernel applies"})


def refused_for(nodes, seconds):
    t0, tries = time.time(), 0
    while time.time() - t0 < seconds:
        tries += 1
        if any(put(n, "k", "x", 1.0) for n in nodes):
            return {"accepted_after_s": round(time.time() - t0, 2), "tries": tries}
        time.sleep(0.1)
    return {"accepted_after_s": None, "tries": tries, "watched_s": seconds, "leader": leader(nodes)}


def majority():
    out = {"kills": []}
    with Stack("fence", "e1 e2 e3") as st:
        for i in range(10):
            lead = W.wait_until(lambda: leader(PORTS), 30, 0.1, "a leader") or leader(PORTS)
            W.wait_until(lambda: all(status(n) and status(n)[1] for n in PORTS), 30, 0.2, "all up")
            time.sleep(random.uniform(1.5, 2.5))
            lead = leader(PORTS); old = status(lead); rest = [n for n in PORTS if n != lead]
            W.docker(f"kill {st.c(lead)}"); t0 = time.perf_counter(); r = {"killed": lead}
            while "write_s" not in r and time.perf_counter() - t0 < 20:
                if "leader_s" not in r:
                    for n in rest:
                        s = status(n)
                        if s and s[1] and s[1] != old[0]:
                            r.update(leader_s=round(time.perf_counter() - t0, 3), term_before=old[2], term_after=s[2]); break
                elif put(rest[0], "after", str(i)):
                    r["write_s"] = round(time.perf_counter() - t0, 3)
                time.sleep(0.01)
            W.log(r); out["kills"].append(r); W.docker(f"start {st.c(lead)}")
            W.wait_until(lambda: status(lead) and status(lead)[1], 30, 0.2, "restarted")
        xs = sorted(k["leader_s"] for k in out["kills"]); out["leader_median_s"] = round((xs[4] + xs[5]) / 2, 2); out["leader_min_s"], out["leader_max_s"] = xs[0], xs[-1]
        for n in ("e1", "e2"):
            W.docker(f"kill {st.c(n)}")
        out["three_nodes_two_killed"] = refused_for(["e3"], 10); W.log(out["three_nodes_two_killed"])
    with Stack("two") as st:
        assert put("e1", "k", "before", 3)
        W.docker(f"kill {st.c('e1')}")
        out["two_nodes_one_killed"] = refused_for(["e2"], 10); W.log(out["two_nodes_one_killed"])
    save("majority", out)


def stopped():
    """three more repeats of the two cases without a majority; each time a write is accepted first, and again after the restart"""
    out = {"three_nodes_two_killed": [], "two_nodes_one_killed": []}
    with Stack("fence", "e1 e2 e3") as st:
        for left in PORTS:
            dead = [n for n in PORTS if n != left]
            assert W.wait_until(lambda: put(left, "k", "before", 1), 30, 0.2, "writes before")
            W.docker("kill " + " ".join(st.c(n) for n in dead)); r = {"left": left, **refused_for([left], 10)}
            W.docker("start " + " ".join(st.c(n) for n in dead)); r["writes_again_after_restart"] = bool(W.wait_until(lambda: put(left, "k", "after", 1), 30, 0.2, "writes after"))
            W.log(r); out["three_nodes_two_killed"].append(r)
    with Stack("two") as st:
        for left, dead in (("e1", "e2"), ("e2", "e1"), ("e1", "e2")):
            assert W.wait_until(lambda: put(left, "k", "before", 1), 30, 0.2, "writes before")
            W.docker(f"kill {st.c(dead)}"); r = {"left": left, **refused_for([left], 10)}
            W.docker(f"start {st.c(dead)}"); r["writes_again_after_restart"] = bool(W.wait_until(lambda: put(left, "k", "after", 1), 30, 0.2, "writes after"))
            W.log(r); out["two_nodes_one_killed"].append(r)
    save("stopped", out)


def cost():
    reps = []
    with Stack("fence", "e1 e2 e3"):
        lead = leader(PORTS)
        for _ in range(3):
            def seq(f, n):
                xs = []
                for i in range(n):
                    t = time.perf_counter(); f(i); xs.append((time.perf_counter() - t) * 1e3)
                return W.summarize(xs)
            r = {"put": seq(lambda i: put(lead, f"k{i%100}", "v" * 100, 5) or 1 / 0, 2000),
                 "read_majority": seq(lambda i: post(lead, "kv/range", {"key": b64("k1")}, 5).json()["kvs"], 2000),
                 "read_local": seq(lambda i: post(lead, "kv/range", {"key": b64("k1"), "serializable": True}, 5).json()["kvs"], 2000)}
            W.log({k: round(v["p50"], 2) for k, v in r.items()}); reps.append(r)
    med = lambda k: sorted(r[k]["p50"] for r in reps)[1]
    save("cost", {"repeats": reps, "p50_ms": {k: round(med(k), 2) for k in reps[0]}})


async def fence_async(modes):   # mode: (check, freeze, the second one's target[, "dies"]), check and freeze as in l10_worker.py; "dies": killed, not continued
    out = {"ttl_s": 5, **{m: [] for m in modes}}
    db = await asyncpg.connect("postgres://app:app@127.0.0.1:55532/app")
    for i in range(1, 4):
        await db.execute(f"CREATE SCHEMA m{i}; CREATE TABLE m{i}.messages(id int PRIMARY KEY, grp int, body text);"
                         f"CREATE TABLE m{i}.group_tokens(grp int PRIMARY KEY, token bigint NOT NULL)")
    await db.execute("CREATE TABLE shard_map(grp int PRIMARY KEY, home int NOT NULL, token bigint NOT NULL DEFAULT 0)")
    for trial in range(10):
        for mode, (check, freezes, target2, *dies) in modes.items():
            await db.execute("TRUNCATE m1.messages, m2.messages, m3.messages, shard_map; INSERT INTO shard_map VALUES (5, 1, 0);"
                             "TRUNCATE m1.group_tokens, m2.group_tokens, m3.group_tokens;"
                             "INSERT INTO m1.messages SELECT g, 5, 'message ' || g FROM generate_series(1,100) g")
            ev = []
            def start(name, target, freeze):
                return subprocess.Popen([PY, "-B", f"{HERE}/l10_worker.py", name, str(target), str(check), str(freeze), "5"],
                                        stdout=subprocess.PIPE, text=True, cwd=HERE)
            a = start("coordinator 1", 2, freezes)
            _, st = os.waitpid(a.pid, os.WUNTRACED); assert os.WIFSTOPPED(st); t0 = time.time()
            if dies: os.kill(a.pid, signal.SIGKILL)
            b = start("coordinator 2", target2, 0); bout, _ = b.communicate(timeout=60)
            if b.returncode: os.kill(a.pid, signal.SIGKILL); raise RuntimeError(bout)
            t_b = time.time()
            for k in range(101, 111):   # ten more messages: the app looks the group up in the map and writes where it points
                h = await db.fetchval("SELECT home FROM shard_map WHERE grp=5")
                await db.execute(f"INSERT INTO m{h}.messages VALUES ($1, 5, 'message ' || $1::int)", k)
            before = await db.fetchval("SELECT home FROM shard_map WHERE grp=5")
            dies or os.kill(a.pid, signal.SIGCONT); aout, _ = a.communicate(timeout=60)
            home = await db.fetchval("SELECT home FROM shard_map WHERE grp=5")
            seen = await db.fetchval(f"SELECT count(*) FROM m{home}.messages WHERE grp=5")
            evs = sorted([json.loads(x) for x in (aout + bout).splitlines()], key=lambda e: e["t"])
            for e in evs: e["t"] = round(e["t"] - t0, 3)
            r = {"home_before_wake": before, "home_end": home, "messages_sent": 110, "messages_seen": seen,
                 "lock_passed_after_s": next(e["t"] for e in evs if e["who"] == "coordinator 2" and e["ev"] == "lock"), "events": evs}
            W.log(mode, trial, {k: v for k, v in r.items() if k != "events"}); out[mode].append(r)
    await db.close(); return out


def fence():
    with Stack("fence"):
        out = asyncio.run(fence_async({"plain": (0, 1, 3), "fenced": (2, 1, 3)}))
    save("fence", out)


def delete():
    with Stack("fence"):
        out = asyncio.run(fence_async({"map_checks": (1, 2, 1), "machines_check": (2, 2, 1)}))
    save("delete", out)


def restart():   # coordinator 1 dies after its write to the map; coordinator 2 has the same job
    with Stack("fence"):
        out = asyncio.run(fence_async({"same_job": (2, 2, 2, "dies")}))
    save("restart", out)


async def size_async():
    db = await asyncpg.connect("postgres://app:app@127.0.0.1:55532/app"); R = random.Random(1)
    await db.execute("CREATE TABLE messages (id bigserial PRIMARY KEY, conversation_id bigint NOT NULL, role text NOT NULL, content text NOT NULL,"
                     " tokens integer NOT NULL DEFAULT 0, created_at timestamptz NOT NULL DEFAULT now()); CREATE INDEX messages_conversation ON messages(conversation_id, id)")
    txt = lambda n: "".join(R.choices(string.ascii_lowercase + "     ", k=n))
    n = 100000
    for s in range(0, n, 10000):
        rows = []
        for i in range(s, s + 10000):
            rows += [(i // 3, "user", txt(100), 25), (i // 3, "assistant", txt(1024), 256)]
        await db.copy_records_to_table("messages", records=rows, columns=["conversation_id", "role", "content", "tokens"])
    b = await db.fetchval("SELECT pg_total_relation_size('messages')"); await db.close()
    return {"exchanges": n, "bytes": b, "bytes_per_exchange": round(b / n), "gb_per_day_at_10m": round(b / n * 1e7 / 1e9, 1), "tb_per_year": round(b / n * 1e7 * 365 / 1e12, 1)}


def size():
    with Stack("fence", "pg"):
        save("size", asyncio.run(size_async()))


for a in sys.argv[1:]:
    W.log("run", a); globals()[a]()
