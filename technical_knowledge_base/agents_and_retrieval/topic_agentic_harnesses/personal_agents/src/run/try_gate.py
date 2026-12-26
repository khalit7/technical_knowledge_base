"""Tries the gate. usage: python3 -B try_gate.py   (prints the table of all decisions; exit 1 when a check fails)"""
from gate import UNDO, Held, answer, decide, owner_orders
WHO = ["the owner", "the clock", "another sender"]
print(f"{'':22}" + "".join(f"{w:26}" for w in WHO))
for a in [*UNDO, "delete_everything"]: print(f"{a:22}" + "".join(f"{decide(a, 'x', w, [], 3):26}" for w in WHO))
row = lambda a: [decide(a, "0107", w, [], 3) for w in WHO]
assert row("read_shelf") == ["allow"] * 3 and row("change_standing_text") == ["refuse"] * 3
assert row("place_order") == ["ask", "hold", "refuse"] == row("never_heard_of") == row("open_address") == row("send_message"), "what leaves the house never counts as harmless"
assert row("fill_in_form") == ["allow", "allow", "hold"]
done = []; do = lambda h: done.append((h.action, h.args)); order = lambda: Held("place_order", "0107", {"count": 16}, "4 left", until=17)
clock = lambda held, now, about="0107": decide("place_order", about, "the clock", held, now); yes, no = (lambda h: True), (lambda h: False)
# waiting: counts until its time limit and no longer (the gate before 26 December blocked for ever)
h = order(); assert [clock([h], t) for t in (3.5, 17, 17.5)] == ["refuse", "refuse", "hold"] and clock([h], 3.5, "0301") == "hold", "unanswered: free again after the time limit; another product is free at once"
assert decide("place_order", "0107", "the owner", [h], 3.5) == "ask", "the owner is never blocked"
# done: once, and then until the goods have arrived
assert answer(h, True, 9, yes, do) == "done" and answer(h, True, 9, yes, do) == "done" and len(done) == 1, "a second yes must do nothing"
assert [clock([h], t) for t in (9.5, 57, 57.5)] == ["refuse", "refuse", "hold"]
# rejected: one day
n = order(); assert answer(n, False, 9, yes, do) == "rejected" and len(done) == 1 and [clock([n], t) for t in (9.5, 33, 33.5)] == ["refuse", "refuse", "hold"], "a no counts for a day, not for ever"
# expired: at once free
for e, at, why in ((order(), 18, yes), (order(), 9, no)): assert answer(e, True, at, why, do) == "expired" and clock([e], at) == "hold" and len(done) == 1
# the owner orders while an entry waits: a late yes to the night's message must not order again (until 26 December it did)
late = order(); L = [late]; assert owner_orders("place_order", "0107", {"count": 16}, L, 8, do) == "done" and len(done) == 2
assert answer(late, True, 9, yes, do) == "expired" and answer(L[-1], True, 9, yes, do) == "done" and len(done) == 2 and clock(L, 9.5) == "refuse"
# the owner orders after a yes, and nothing is sent: the first order still counts
f = lambda h: "button not pressed"; L = [order()]; answer(L[0], True, 9, yes, do); assert owner_orders("place_order", "0107", {"count": 4}, L, 10, f) == "expired" and clock(L, 11) == "refuse"
# the form did not agree and nothing was sent: free again; no word of what happened (a crash): it counts as sent
b = order(); assert answer(b, True, 9, yes, f) == "expired" and clock([b], 9.5) == "hold"
def crash(h): raise OSError
c = order()
try: answer(c, True, 9, yes, crash)
except OSError: pass
assert c.state == "done" and clock([c], 9.5) == "refuse" and answer(c, True, 10, yes, do) == "done" and len(done) == 3
# any order of events for one need, all paths of up to 5 steps: with answers to old messages too (M keeps every message): never two orders by the clock's entries, and only the owner's own order can add one
import itertools
for path in itertools.product(("clock asks", "yes to oldest", "yes to newest", "no to newest", "owner orders", "15 hours pass"), repeat=5):
    L, M, sent, own, t = [], [], [], 0, 3; send = lambda h: sent.append(h.why)
    for ev in path:
        t += 15 if ev == "15 hours pass" else 1
        if ev == "clock asks" and clock(L, t) == "hold": M.append(Held("place_order", "0107", {"count": 16}, "4 left", until=t + 14)); L.append(M[-1])
        elif ev == "owner orders": own += 1; owner_orders("place_order", "0107", {"count": 16}, L, t, send)
        elif M and ev[:2] in ("ye", "no"): answer(M[0 if "oldest" in ev else -1], ev[0] == "y", t, yes, send)
    assert sent.count("4 left") <= 1 and sent.count("by the owner") == own and "by the owner" not in sent[:sent.index("4 left")] if "4 left" in sent else len(sent) == own, path
print("all checks passed")
