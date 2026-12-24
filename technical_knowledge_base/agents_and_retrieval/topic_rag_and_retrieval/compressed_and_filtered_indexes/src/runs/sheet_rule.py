"""The filter on lesson 5's forty points (its picture.json, read only): seven points are allowed. Filter first, filter after and filter inside the graph, step by step. Writes out/sheet.json.   usage: python -B sheet.py [try]"""
import json, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(f'{HERE}/../../../vector_indexes/src/picture/picture.json')); X, q = P['points'], P['q']; L = {int(k): v for k, v in P['graph']['links'].items()}
d = {i + 1: round(((x[0] - q[0]) ** 2 + (x[1] - q[1]) ** 2) ** .5, 2) for i, x in enumerate(X)}
def inside(ok, ef, every=False):
    """best: allowed points only, at most ef. todo: every point worth walking through. Stop when best holds ef and the nearest unopened point is farther than all of best."""
    best = []; todo = [(d[1], 1)]; seen = {1}; steps = []; best = [(d[1], 1)] if 1 in ok else []
    while todo:
        todo.sort(); a, u = todo[0]
        if len(best) == ef and a > best[-1][0]: break
        todo.pop(0); new = []
        for v in L[u]:
            if v in seen: continue
            seen.add(v); new.append(v)
            if len(best) < ef or d[v] < best[-1][0]:
                todo.append((d[v], v))
                if v in ok: best = sorted(best + [(d[v], v)])[:ef]
        steps.append(dict(open=u, new=new, best=[b for _, b in best], compared=len(seen)))
    return steps, [b for _, b in best], len(seen)
def show(ok):
    t = sorted(ok, key=d.get)[:3]; s, b, n = inside(ok, 3); return t, s, b, n
