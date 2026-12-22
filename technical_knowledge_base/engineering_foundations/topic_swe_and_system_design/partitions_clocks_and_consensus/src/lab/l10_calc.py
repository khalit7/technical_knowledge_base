"""Everything on the page that is calculated: the small ring, hash mod 3 against mod 4, the clocks of sections 3 to 5, the majority
table, every interleaving of two coordinators (section 9), and Raft's vote rule on section 8's case. Writes ../runs/l10_calc.json."""
import itertools, json, os
from collections import Counter
from types import SimpleNamespace as NS
from l10_printed import *
H = os.path.dirname(os.path.abspath(__file__)); out = {}
U = [f"user {i}" for i in range(1, 9)]; M = [f"db-{i}" for i in range(1, 5)]
a = {u: owner(u, M[:3]) for u in U}; b = {u: owner(u, M) for u in U}
out["ring"] = {"machines": {m: place(m) for m in M}, "users": {u: place(u) for u in U}, "before": a, "after": b, "moved": [u for u in U if a[u] != b[u]]}
assert all(b[u] == "db-4" for u in out["ring"]["moved"])
m3 = {u: hash_of(u) % 3 for u in U}; m4 = {u: hash_of(u) % 4 for u in U}
out["mod"] = {"hash": {u: hash_of(u) for u in U}, "mod3": m3, "mod4": m4, "moved": [u for u in U if m3[u] != m4[u]],
              "more": {i: hash_of(f"user {i}") % 3 for i in range(9, 13)}}
big = [f"user {i}" for i in range(1, 100001)]
out["mod_share_100k"] = sum(hash_of(u) % 3 != hash_of(u) % 4 for u in big) / len(big)
# range: users 1..8 on three machines in ranges
# sections 3 to 5: Ana edits on server 1, Ben (having seen it) on server 2, Cy (offline) on server 3
out["skew"] = {"ahead_ms": 120, "ana_true": 0, "ana_stamp": 120, "arrives_true": 20, "ben_true": 50, "ben_stamp": 50}
out["skew"]["kept"] = max((120, "Lisbon trip"), (50, "Porto trip"))[1]
L = {}; L["ana"] = on_event(0); L["s2_gets_ana"] = on_receive(0, L["ana"]); L["ben"] = on_event(L["s2_gets_ana"]); L["cy"] = on_event(0)
L["s1_gets_ben"] = on_receive(L["ana"], L["ben"]); L["s1_gets_cy"] = on_receive(L["s1_gets_ben"], L["cy"]); out["lamport"] = L
def ev(v, i): v = list(v); v[i] += 1; return v
def rc(v, w, i): return ev([max(x, y) for x, y in zip(v, w)], i)
V = {}; V["ana"] = ev([0, 0, 0], 0); V["s2_gets_ana"] = rc([0, 0, 0], V["ana"], 1); V["ben"] = ev(V["s2_gets_ana"], 1); V["cy"] = ev([0, 0, 0], 2)
V["s1_gets_ben"] = rc(V["ana"], V["ben"], 0); V["s1_gets_cy"] = rc(V["s1_gets_ben"], V["cy"], 0); out["vector"] = V
assert happened_before(V["ana"], V["ben"]) and concurrent(V["ben"], V["cy"]) and concurrent(V["ana"], V["cy"])
# Lamport's condition on the whole history: before(a, b) implies a smaller number
for x, y in itertools.permutations(V, 2):
    if happened_before(V[x], V[y]): assert L[x] < L[y]
out["majority"] = {n: {"majority": n // 2 + 1, "may_fail": n - (n // 2 + 1)} for n in (1, 2, 3, 4, 5, 7)}
for n in range(1, 8):   # any two majorities share a machine
    k = n // 2 + 1; assert all(set(p) & set(q) for p in itertools.combinations(range(n), k) for q in itertools.combinations(range(n), k))
# section 9: two coordinators, tokens 1 and 2. Fenced: office (stamp and read in one statement), write (only if my token is on the row).
# Unfenced: read, write. Either may die between its steps. Bad: coordinator 1 changes the map after coordinator 2 has read it.
def run(order, fenced):
    row = {"home": 1, "tok": 0}; seen = {}; bad = False; two_read = False
    for who in order:
        target = {1: 2, 2: 3}[who]
        if who not in seen:
            if fenced:
                if row["tok"] < who: row["tok"] = who; seen[who] = row["home"]
                else: seen[who] = None
            else: seen[who] = row["home"]
            two_read |= who == 2
        elif seen[who] is not None and (not fenced or row["tok"] == who):
            if who == 1 and two_read: bad = True
            row["home"] = target
    return bad, row
res = {}
for fenced in (False, True):
    orders = {tuple(p) for k1 in range(3) for k2 in range(3) for p in itertools.permutations([1] * k1 + [2] * k2)}   # 0, 1 or 2 steps done before dying
    r = [run(o, fenced) for o in sorted(orders)]
    res["fenced" if fenced else "plain"] = {"orders": len(orders), "bad": sum(x[0] for x in r)}
assert res["fenced"]["bad"] == 0 and res["plain"]["bad"] > 0; out["interleavings"] = res
# section 8's vote: node 1 lacks the entry "free"; node 2 has it. (term of last entry, number of entries)
n1, n2 = NS(term=2, voted_for=None, last=(1, 1)), NS(term=2, voted_for=None, last=(2, 2))
out["votes"] = {"node1_asks_node2": on_vote_request(n2, 3, "node 1", n1.last), "node2_asks_node1": on_vote_request(n1, 4, "node 2", n2.last)}
assert out["votes"] == {"node1_asks_node2": False, "node2_asks_node1": True}
json.dump(out, open(H + "/../runs/l10_calc.json", "w"), indent=1); print(json.dumps(out))
