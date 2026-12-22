"""The small programs the page prints in sections 2, 4, 5 and 8, exactly as printed. l10_calc.py runs them."""
# --- section 2
from bisect import bisect_left
from hashlib import sha1

def hash_of(name):       # a large whole number, fixed for a name
    return int.from_bytes(sha1(name.encode()).digest()[:4], "big")

def place(name):         # its place on the circle, 0 to 99
    return hash_of(name) % 100

def owner(user, machines):
    points = sorted((place(m), m) for m in machines)
    i = bisect_left(points, (place(user), ""))
    return points[i % len(points)][1]    # past the end: the first

# --- section 4
def on_event(mine):              # an edit made here
    return mine + 1

def on_receive(mine, theirs):    # theirs: the number on the message
    return max(mine, theirs) + 1

# --- section 5
def happened_before(a, b):
    return a != b and all(x <= y for x, y in zip(a, b))

def concurrent(a, b):
    return (a != b and not happened_before(a, b)
            and not happened_before(b, a))

# --- section 8
def on_vote_request(me, term, candidate, their_last):
    if term > me.term:    # a newer election: forget the old vote
        me.term, me.voted_for = term, None
    if (term == me.term
            and me.voted_for in (None, candidate)
            and their_last >= me.last):
        me.voted_for = candidate    # on disk before answering
        return True
    return False
