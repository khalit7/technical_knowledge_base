"""Section 9: every order in which two coordinators can take their steps, each one dying after any number of them (0 to all).
Coordinator 1 (token 1) moves the group from machine 1 to machine 2. Coordinator 2 (token 2) moves it from wherever the map says
to machine 1, 2 or 3: machine 1 is the case that matters, moving the group back to where it came from. Steps:
  stamp  put the token on the map's row and read the row's home (one statement; refused if the row has a higher token)
  fetch  read the group's messages from that home        put  write them to the target      (four-step count: fetch and put are one)
  write  change the map, only if my token is still on the row
  delete empty the old home
Who checks the token:
  map       the map only (what the first version of the page did)
  later     the map only, and the old copy is deleted later by whoever holds the newest token, after reading the map again (one
            more step, look, before the delete, which then empties every machine that is not the home it saw)
  machines  the map, and every machine: put and delete are refused if that machine has seen a higher token for the group
A coordinator stops if the map already names its target ("already there"). machines_no_rule is the last case without that rule;
its orders include the plain restart: coordinator 1 writes the map and dies, coordinator 2 has the same job (target 2).
A machine that has never heard a token for the group accepts any (0 here, no row in l10_code.py). put empties the group on the
target first, so nothing left there by an earlier move survives.
An order is bad if at its end the machine the map names does not hold all messages.
three_coordinators: a third one (token 3; also a retry of either job under a new token), every choice of targets for all three,
and up to two changes by the app between moves (a message added, one deleted), written where the map points. A change made while
the newest coordinator is between fetch and write means that this one is dead (the runs leave out writes during a move). All
reachable states are visited instead of counting orders; every one is a possible end. Writes ../runs/l10_orders.json."""
import itertools, json, os
H = os.path.dirname(os.path.abspath(__file__)); ALL = frozenset(range(100))


def orders(n):   # k1 steps of coordinator 1 and k2 of coordinator 2, mixed in every way
    for k1, k2 in itertools.product(range(n + 1), repeat=2):
        for pos in itertools.combinations(range(k1 + k2), k1):
            yield [1 if i in pos else 2 for i in range(k1 + k2)]


def run(order, steps, target, check, rule=True):
    home, tok = 1, 0; data = {1: ALL, 2: frozenset(), 3: frozenset()}; seen = {1: 0, 2: 0, 3: 0}
    done, st = {1: 0, 2: 0}, {1: {}, 2: {}}

    def machine(m, who):   # the machine's own check: refuse a token lower than the highest it has seen
        if check == "machines":
            if who < seen[m]: return False
            seen[m] = who
        return True
    for who in order:
        s = st[who]; names = steps[done[who]]; done[who] += 1
        for name in names:
            if s.get("out"): break
            if name == "stamp":
                if tok >= who: s["out"] = True
                else: tok = who; s["home"] = home
                if rule and s.get("home") == target[who]: s["out"] = True       # already there: nothing to move
            elif name == "fetch": s["rows"] = data[s["home"]]
            elif name == "put":
                if machine(target[who], who): data[target[who]] = s["rows"]
                else: s["out"] = True
            elif name == "write":
                if tok == who: home = target[who]
                else: s["out"] = True
            elif name == "look": s["keep"] = home if tok == who else None
            elif name == "delete":
                for m in ([s["home"]] if check != "later" else [m for m in data if s["keep"] and m != s["keep"]]):
                    if machine(m, who): data[m] = frozenset()
    return data[home] != ALL, home


FOUR = [("stamp",), ("fetch", "put"), ("write",), ("delete",)]
FIVE = [("stamp",), ("fetch",), ("put",), ("write",), ("delete",)]
LATER = [("stamp",), ("fetch",), ("put",), ("write",), ("look",), ("delete",)]
out = {"setup": __doc__}
for name, steps, check in (("map_4", FOUR, "map"), ("map_5", FIVE, "map"), ("later_6", LATER, "later"), ("machines_4", FOUR, "machines"), ("machines_5", FIVE, "machines"), ("machines_no_rule", FIVE, "machines")):
    out[name] = {}
    for t2 in (1, 2, 3):
        rs = [(o, run(o, steps, {1: 2, 2: t2}, check, name != "machines_no_rule")) for o in orders(len(steps))]; bad = [o for o, r in rs if r[0]]
        out[name][f"coordinator_2_to_{t2}"] = {"orders": len(rs), "bad": len(bad), "shortest_bad": min(bad, key=len) if bad else None}
assert run([1, 1, 1, 1, 2, 2, 2, 2, 2], FIVE, {1: 2, 2: 2}, "machines", False)[0] and not run([1, 1, 1, 1, 2, 2, 2, 2, 2], FIVE, {1: 2, 2: 2}, "machines")[0]


def explore(targets, rule=True, empty=True):
    """Every reachable state. st[c] = (steps done, or 9 when stopped; home it read; rows it fetched). Returns (states, bad states)."""
    start = (1, 0, (frozenset({0, 1}), frozenset(), frozenset()), (0, 0, 0), ((0, 0, None),) * 3, frozenset({0, 1}), 0)
    todo, seen_states, bad = [start], {start}, 0
    while todo:
        home, tok, data, seen, st, truth, ev = todo.pop(); bad += data[home - 1] != truth; nxt = []
        for c in range(3):
            k, h, rows = st[c]; who, tgt = c + 1, targets[c]; H2, T2, D, S, new = home, tok, list(data), list(seen), None
            if k >= 5: continue
            def ok(m):
                if who < S[m - 1]: return False
                S[m - 1] = who; return True
            if k == 0:
                if tok >= who: new = (9, 0, None)
                else: T2 = who; new = (9, 0, None) if rule and home == tgt else (1, home, None)
            elif k == 1: new = (2, h, data[h - 1])
            elif k == 2:
                if ok(tgt): D[tgt - 1] = rows if empty else D[tgt - 1] | rows; new = (3, h, None)
                else: new = (9, 0, None)
            elif k == 3:
                if tok == who: H2 = tgt; new = (4, h, None)
                else: new = (9, 0, None)
            else:
                if ok(h): D[h - 1] = frozenset()
                new = (9, 0, None)
            nxt.append((H2, T2, tuple(D), tuple(S), st[:c] + (new,) + st[c + 1:], truth, ev))
        if ev < 2:   # the app adds or deletes a message where the map points; a newest coordinator in the middle of its move is dead
            s2 = tuple((9, 0, None) if c + 1 == tok and 2 <= s[0] <= 3 else s for c, s in enumerate(st))
            here = data[home - 1]
            for change in [here | {10 + ev}] + [here - {m} for m in here]:
                D = list(data); D[home - 1] = frozenset(change); nxt.append((home, tok, tuple(D), seen, s2, frozenset(change), ev + 1))
        for n in nxt:
            if n not in seen_states: seen_states.add(n); todo.append(n)
    return len(seen_states), bad


for name, kw in (("three_coordinators", {}), ("three_no_rule", {"rule": False}), ("three_put_does_not_empty", {"empty": False})):
    rs = {"".join(map(str, t)): explore(t, **kw) for t in itertools.product((1, 2, 3), repeat=3)}
    out[name] = {"target_choices": len(rs), "states": sum(a for a, _ in rs.values()), "bad": sum(b for _, b in rs.values())}
assert out["three_coordinators"]["bad"] == 0
assert all(v["bad"] == 0 for k in ("machines_4", "machines_5") for v in out[k].values()) and out["map_4"]["coordinator_2_to_1"]["bad"] > 0
json.dump(out, open(H + "/../runs/l10_orders.json", "w"), indent=1)
for k, v in out.items():
    if k != "setup": print(k, json.dumps(v))
