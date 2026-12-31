# The scan's core exactly as printed on the page (section 2), run on the four tests' items and checked against scan.py.
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import items as I
items = [x["text"] for x in I.items()]
norm = I.norm

index = {}                                   # 8-gram -> list of (item, position in the item)
for i, item in enumerate(items):
    w = norm(item)
    for q in range(len(w) - 7):
        index.setdefault(tuple(w[q:q + 8]), []).append((i, q))

def check(page):
    w, hits = norm(page), {}
    for p in range(len(w) - 7):              # one pass over the page
        for i, q in index.get(tuple(w[p:p + 8]), []):
            hits.setdefault(i, []).append((p, q))
    out = []
    for i, pairs in hits.items():            # only items with a shared 8-gram
        n = len(norm(items[i]))
        covered = {q + j for p, q in pairs for j in range(8)}
        found, best = set(pairs), 0
        for p, q in found:                   # a run of found 8-grams: page and item move together
            if (p - 1, q - 1) in found: continue
            r = 1
            while (p + r, q + r) in found: r += 1
            best = max(best, r)
        out.append((i, len(covered) / n, best + 7))   # coverage, longest match in words
    return out

if __name__ == "__main__":
    import scan as S, pyarrow.parquet as pq
    W = os.path.expanduser("~/kb_data/data/world")
    sys.path.insert(0, I.W); import world
    P = json.load(open(os.path.expanduser("~/kb_data/data/l9/gen/pairs_to_label.json")))
    docs = sorted({int(p["doc"]) for p in P if p["kind"] == "first_wet"})
    same = diff = 0
    for d in docs:
        t = pq.read_table(world.path("texts", "first_wet", f"{d // 100000:03d}.parquet"), filters=[("doc", "=", d)]).to_pylist()[0]["text"]
        a = sorted((i, round(c, 6), l) for i, c, l in check(t))
        b = sorted((i, round(c, 6), l) for i, g, c, l in S.check(norm(t)))
        same += a == b; diff += a != b
        if a != b: print("differs", d, a[:3], b[:3])
    print(json.dumps({"pages": len(docs), "same": same, "differ": diff}))
