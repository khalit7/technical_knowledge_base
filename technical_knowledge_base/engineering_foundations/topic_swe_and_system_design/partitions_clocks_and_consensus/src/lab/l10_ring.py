"""Section 2's figure with 10,000 users, recomputed in Python: hash mod the number of machines against consistent hashing, adding
one machine. The same hash as parts/41_js_ring.js (32-bit FNV-1a, then MurmurHash3's finalizer). Writes ../runs/l10_ring.json."""
import bisect, json, os

M = 0xFFFFFFFF


def h(s):
    x = 0x811C9DC5
    for c in s.encode():
        x = ((x ^ c) * 0x01000193) & M
    x ^= x >> 16; x = x * 0x85EBCA6B & M; x ^= x >> 13; x = x * 0xC2B2AE35 & M
    return x ^ x >> 16


KEYS = [h(f"user:{i}") for i in range(10000)]


def ring(n, v):
    t = sorted((h(f"node-{m}-vn-{j}"), m) for m in range(n) for j in range(v)); hs = [a for a, _ in t]
    return [t[bisect.bisect_left(hs, k) % len(t)][1] for k in KEYS]


def compare(a, b, n):
    before = [a.count(m) for m in range(n)]
    return {"before": before, "after": [b.count(m) for m in range(n + 1)], "moved": sum(x != y for x, y in zip(a, b)),
            "moved_to_old": sum(x != y and y != n for x, y in zip(a, b)), "imb": round(max(before) / (len(KEYS) / n), 4)}


if __name__ == "__main__":
    out = {}
    for n in range(2, 11):
        out[f"mod_{n}"] = compare([k % n for k in KEYS], [k % (n + 1) for k in KEYS], n)
        for v in (1, 4, 16, 64, 128, 256):
            out[f"ring_{n}_{v}"] = compare(ring(n, v), ring(n + 1, v), n)
    assert all(d["moved_to_old"] == 0 for k, d in out.items() if k.startswith("ring"))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs", "l10_ring.json"), "w"))
    print({k: out[k] for k in ("mod_4", "ring_4_1", "ring_4_64")})
