"""Pool extraction cost: the world's own trafilatura extraction log (one line per WARC: HTML pages, seconds) and our resiliparse
log, scaled to the pool's 200 WARCs. Reads ~/kb_data/data/world/logs/*.log and ~/kb_data/data/l3/logs/resi.log (read only);
writes out/l3_cost.json."""
import glob, json, os
H = os.path.expanduser("~")
def rows(files, key):
    out = {}
    for f in files:
        for l in open(f, errors="replace"):
            if '"html"' in l and key in l and "{" in l:
                try: d = json.loads(l[l.index("{"):])
                except ValueError: continue
                out[d["ix"]] = d
    return list(out.values())
tr = rows(glob.glob(f"{H}/kb_data/data/world/logs/*.log"), '"timeouts"')
rs = rows([f"{H}/kb_data/data/l3/logs/resi.log"], '"extract_s"')
def summ(r):
    pages = sum(d["html"] for d in r); s = sum(d["extract_s"] for d in r)
    return {"warcs": len(r), "pages": pages, "seconds": s, "ms_per_page": 1000 * s / pages, "pool_hours": 200 * s / len(r) / 3600}
out = {"trafilatura": summ(tr), "resiliparse": summ(rs), "pool_pages_est": round(200 * sum(d["html"] for d in tr) / len(tr))}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "l3_cost.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
