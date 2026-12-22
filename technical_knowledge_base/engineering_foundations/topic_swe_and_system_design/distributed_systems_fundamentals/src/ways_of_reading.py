"""Section 5's table "Where our Postgres stands": for four ways of reading, which of histories 1 to 4 can happen, and which promise holds.
Tries every order of events in a small model; writes ways_of_reading.json (read by lab/l9_data.py). Run: python3 -B src/ways_of_reading.py

Model: every write goes to the primary and takes effect at one instant between its start and its answer; the log is the list of writes.
Each replica replays that one log in order, one entry at a time, whenever it likes. A read happens at one instant between its start and its answer:
  primary   on the primary
  any       on any replica, chosen anew for each read
  same      on the replica the user is tied to (every way of tying users to replicas is tried)
  position  on any replica that has replayed the user's own last write; if the chosen one has not, on the primary.
            A user who has written nothing has no position and reads the replica (section 2's code)
  position_and_last_read  the same test, with the position of the user's last read remembered too (not in the table; the sentence under it)
Two checks: (1) can the history happen, for one, two and three replicas; (2) do read-your-writes, monotonic reads and "never stale"
hold in every run of two users with up to three writes (two replicas)."""
import itertools
import json
import os
from histories_def import HIST

HERE = os.path.dirname(os.path.abspath(__file__))
WAYS = ("primary", "any", "same", "position", "position_and_last_read")
# the example under the table: Ana writes, Ben writes, then Ana reads Ben's change and after that her own older one
BACK = [dict(p=1, s=0, e=1, f="w", v=1), dict(p=2, s=2, e=3, f="w", v=2), dict(p=1, s=4, e=5, f="r", v=2), dict(p=1, s=6, e=7, f="r", v=1)]


def servers(way, user, pos, reps, n, tie):
    """the versions a read by this user may be answered from; n: entries in the primary's log"""
    if way == "primary":
        return {n}
    if way == "any":
        return set(reps)
    if way == "same":
        return {reps[tie[user]]}
    return {r if r >= pos.get(user, 0) else n for r in reps}


def possible(ops, way, nrep):
    users = sorted({o["p"] for o in ops})
    ties = itertools.product(range(nrep), repeat=len(users)) if way == "same" else [(0,) * len(users)]
    for t in ties:
        tie, seen = dict(zip(users, t)), set()
        stack = [(frozenset(), (), (0,) * nrep, ())]
        while stack:
            st = stack.pop()
            if st in seen:
                continue
            seen.add(st)
            done, log, reps, pos = st
            if len(done) == len(ops):
                return True
            for i, r in enumerate(reps):          # a replica replays one more entry
                if r < len(log):
                    stack.append((done, log, reps[:i] + (r + 1,) + reps[i + 1:], pos))
            for i, o in enumerate(ops):           # an operation takes effect, after all that had ended before it began
                if i in done or any(j not in done and a["e"] < o["s"] for j, a in enumerate(ops)):
                    continue
                if o["f"] == "w":
                    stack.append((done | {i}, log + (o["v"],), reps, tuple(sorted({**dict(pos), o["p"]: len(log) + 1}.items()))))
                else:
                    for k in servers(way, o["p"], dict(pos), reps, len(log), tie):
                        if (log[k - 1] if k else 0) == o["v"]:
                            new = {**dict(pos), o["p"]: max(k, dict(pos).get(o["p"], 0))} if way.endswith("last_read") else dict(pos)
                            stack.append((done | {i}, log, reps, tuple(sorted(new.items()))))
    return False


def promises(way, nrep=2, writes=3):
    """in every run: does a read never miss the user's own write, never go back, never miss any finished write?"""
    ok = dict(read_your_writes=True, monotonic_reads=True, never_stale=True)
    for t in itertools.product(range(nrep), repeat=2):
        seen, stack = set(), [(0, (0,) * nrep, (0, 0), (0, 0))]   # log length, replicas, own last write, newest version read
        while stack:
            st = stack.pop()
            if st in seen:
                continue
            seen.add(st)
            n, reps, own, got = st
            for i, r in enumerate(reps):
                if r < n:
                    stack.append((n, reps[:i] + (r + 1,) + reps[i + 1:], own, got))
            for u in (0, 1):
                if n < writes:
                    stack.append((n + 1, reps, own[:u] + (n + 1,) + own[u + 1:], got))
                for k in servers(way, u, {u: max(own[u], got[u]) if way.endswith("last_read") else own[u]}, reps, n, t):
                    ok["read_your_writes"] &= k >= own[u]
                    ok["monotonic_reads"] &= k >= got[u]
                    ok["never_stale"] &= k == n
                    stack.append((n, reps, own, got[:u] + (max(k, got[u]),) + got[u + 1:]))
    return ok


out = {w: {"can_happen": {f"{k}_replicas": [i + 1 for i in range(4) if possible(HIST[i]["ops"], w, k)] for k in (1, 2, 3)},
           "sees_a_change_then_misses_it": possible(BACK, w, 2), "holds": promises(w)} for w in WAYS}
json.dump(out, open(os.path.join(HERE, "ways_of_reading.json"), "w"), indent=1)
for w in WAYS:
    print(w, out[w])
