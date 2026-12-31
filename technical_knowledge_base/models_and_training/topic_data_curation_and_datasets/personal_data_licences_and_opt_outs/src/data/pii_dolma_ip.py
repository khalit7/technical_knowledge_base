"""Dolma's IP spans split into public (ipaddress is_global) and private, with the same regex and post-rule as pii.py's
dolma_spans (an IP match is skipped when "isbn", "doi" or "#" sits within 100 characters). -> work/pii_dolma_ip.json"""
import os, sys, json, multiprocessing as mp
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pii import D_IP, WIN, is_global, world
H = os.path.expanduser("~/kb_data/data/l10/work")


def one(ix):
    keep = set(world.kept("first_wet", "minhash").tolist())
    t = pq.read_table(world.path("texts", "first_wet", f"{ix:03d}.parquet"), columns=["doc", "text"])
    g = o = 0
    for doc, text in zip(t.column(0).to_pylist(), t.column(1).to_pylist()):
        if doc not in keep: continue
        for m in D_IP.finditer(text):
            ctx = text[max(0, m.start() - WIN):m.end() + WIN]
            if "isbn" in ctx or "doi" in ctx or "#" in ctx: continue
            if is_global(m.group(0)): g += 1
            else: o += 1
    return g, o


if __name__ == "__main__":
    with mp.Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p:
        r = p.map(one, range(200))
    out = dict(d_ip_public=sum(a for a, _ in r), d_ip_private=sum(b for _, b in r))
    json.dump(out, open(f"{H}/pii_dolma_ip.json", "w"), indent=1); print(out)
