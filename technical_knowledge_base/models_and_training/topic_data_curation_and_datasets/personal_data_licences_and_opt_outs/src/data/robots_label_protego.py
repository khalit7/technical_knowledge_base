"""Pass 3 of the opt-out measurement: label every page of first_wet.
For each page: its host's class (robots/hosts.parquet); if the class has a body (200 or 200-via-redirect) and the body is
not an HTML page, parse it with protego (RFC 9309: groups by user agent, longest match wins) and ask can_fetch(url, name)
for Fan et al.'s 13 AI crawler names and "*" (arXiv 2504.06219v2, Appendix B). A page is OPTED OUT if any of the 14 is
disallowed. Also CCBot alone (Common Crawl's own crawler: it should almost never be disallowed, since it fetched the page).
FIRST VERSION, kept for the before/after table: protego picks a group by SUBSTRING (see robots_label.py).
Its outputs were renamed work/robots_docs_protego.parquet and work/robots_summary_protego.json.
usage: venv/bin/python robots_label.py"""
import os, json, collections
import pyarrow as pa, pyarrow.parquet as pq
from protego import Protego
H = os.path.expanduser("~/kb_data/data/l10"); R = f"{H}/robots"
NAMES = ["AI2Bot", "Applebot-Extended", "Bytespider", "CCBot", "CCBot/2.0", "CCBot/1.0", "ClaudeBot", "cohere-training-data-crawler",
         "Diffbot", "Meta-ExternalAgent", "Google-Extended", "GPTBot", "PanguBot", "*"]
hosts = {r["host"]: r for r in pq.read_table(f"{R}/hosts.parquet").to_pylist()}
docs = pq.read_table(f"{H}/work/first_wet_docs.parquet").to_pylist()
parsed, bad = {}, collections.Counter()


def rules(dig):
    if dig in parsed: return parsed[dig]
    raw = open(f"{R}/bodies/{dig}.txt", "rb").read()
    txt = raw.decode("utf-8", "replace")
    if "<html" in txt[:2000].lower() or "<!doctype html" in txt[:2000].lower(): parsed[dig] = None; return None
    try: parsed[dig] = Protego.parse(txt)
    except Exception: parsed[dig] = None; bad["parse_error"] += 1
    return parsed[dig]


rows = []
for d in docs:
    h = hosts[d["host"]]; cls = h["cls"]; flags = {n: False for n in NAMES}
    if h["digest"]:
        rp = rules(h["digest"])
        if rp is None: cls = cls + "-not-robots"
        else:
            for n in NAMES: flags[n] = not rp.can_fetch(d["url"], n)
    rows.append(dict(doc=d["doc"], host=d["host"], tokens=d["tokens"], cls=cls, out=any(flags.values()), **{"no_" + n: v for n, v in flags.items()}))
pq.write_table(pa.Table.from_pylist(rows), f"{H}/work/robots_docs.parquet")
T = sum(r["tokens"] for r in rows); out = [r for r in rows if r["out"]]
hc = collections.Counter(h["cls"] for h in hosts.values())
pc = collections.Counter(r["cls"] for r in rows)
summ = dict(pages=len(rows), tokens=T, hosts=len(hosts), host_classes=dict(hc), page_classes=dict(pc),
            bodies=len({h["digest"] for h in hosts.values() if h["digest"]}),
            pages_out=len(out), tokens_out=sum(r["tokens"] for r in out), hosts_out=len({r["host"] for r in out}),
            per_name_pages={n: sum(r["no_" + n] for r in rows) for n in NAMES},
            per_name_tokens={n: sum(r["tokens"] for r in rows if r["no_" + n]) for n in NAMES},
            only_star_pages=sum(1 for r in rows if r["no_*"] and not any(r["no_" + n] for n in NAMES if n != "*")),
            named_only_pages=sum(1 for r in rows if r["out"] and not r["no_*"]), parse=dict(bad))
json.dump(summ, open(f"{H}/work/robots_summary.json", "w"), indent=1); print(json.dumps(summ, indent=1))
