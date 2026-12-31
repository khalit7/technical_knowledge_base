"""Interim estimate while robots_fetch.py runs: robots_fetch.py fetches the hosts' files in a seeded random host order
(robots/host_order.json), so the hosts at the start of that order whose file is already here are a uniform random sample
of the hosts that have a robots.txt. Labels their pages exactly as robots_label.py does and estimates the share of all
pages and tokens opted out, with a 95% bootstrap interval over hosts (hosts with no file allow everything: 0 out).
usage: venv/bin/python robots_sample.py  -> work/robots_sample.json"""
import os, json, random
import numpy as np, pyarrow.parquet as pq
from protego import Protego
H = os.path.expanduser("~/kb_data/data/l10"); R = f"{H}/robots"
NAMES = ["AI2Bot", "Applebot-Extended", "Bytespider", "CCBot", "CCBot/2.0", "CCBot/1.0", "ClaudeBot", "cohere-training-data-crawler",
         "Diffbot", "Meta-ExternalAgent", "Google-Extended", "GPTBot", "PanguBot", "*"]
order = json.load(open(f"{R}/host_order.json"))
hosts = {r["host"]: r for r in pq.read_table(f"{R}/hosts.parquet").to_pylist()}
docs = pq.read_table(f"{H}/work/first_wet_docs.parquet").to_pandas()
by = {h: g for h, g in docs.groupby("host")}
have = set(f[:-4] for f in os.listdir(f"{R}/bodies") if f.endswith(".txt"))
# the prefix: hosts in order up to the first stretch of 200 missing files (a few failures inside are skipped)
pre, miss = [], 0
for h in order:
    if hosts[h]["digest"] in have: pre.append(h); miss = 0
    else:
        miss += 1
        if miss >= 200: break
pre = pre[:max(0, len(pre) - 50)]   # leave the last few, fetched out of order by the threads
parsed = {}
def rp(d):
    if d not in parsed:
        t = open(f"{R}/bodies/{d}.txt", "rb").read().decode("utf-8", "replace")
        parsed[d] = None if ("<html" in t[:2000].lower() or "<!doctype html" in t[:2000].lower()) else Protego.parse(t)
    return parsed[d]
P, O, T, TO = [], [], [], []
for h in pre:
    g = by[h]; r = rp(hosts[h]["digest"]); o = 0; to = 0
    if r is not None:
        for u, t in zip(g.url, g.tokens):
            if any(not r.can_fetch(u, n) for n in NAMES): o += 1; to += t
    P.append(len(g)); O.append(o); T.append(int(g.tokens.sum())); TO.append(to)
P, O, T, TO = map(np.array, (P, O, T, TO))
body_hosts = [h for h, x in hosts.items() if x["digest"]]
pages_body = int(sum(len(by[h]) for h in body_hosts)); tok_body = int(sum(int(by[h].tokens.sum()) for h in body_hosts))
N, NT = len(docs), int(docs.tokens.sum())
est = lambda idx: (pages_body * O[idx].sum() / P[idx].sum() / N, tok_body * TO[idx].sum() / T[idx].sum() / NT)
pe, te = est(np.arange(len(P)))
rng = np.random.default_rng(0); bs = np.array([est(rng.integers(0, len(P), len(P))) for _ in range(1000)])
res = dict(sample_hosts=len(pre), of_hosts_with_file=len(body_hosts), pages_share=pe, tokens_share=te,
           pages_ci=list(np.percentile(bs[:, 0], [2.5, 97.5])), tokens_ci=list(np.percentile(bs[:, 1], [2.5, 97.5])))
json.dump(res, open(f"{H}/work/robots_sample.json", "w"), indent=1); print(json.dumps(res, indent=1))
