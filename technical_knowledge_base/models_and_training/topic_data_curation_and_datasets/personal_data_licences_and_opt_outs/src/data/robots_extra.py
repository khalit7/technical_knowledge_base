"""After robots_label.py: the figures' extras for section 3 and 4 and the opening's third page.
  work/robots_full_gptbot_hosts.json  hosts whose July 2024 robots.txt disallows GPTBot the whole site (can_fetch("/") is
                                      False for GPTBot)
  work/robots_example.json            the section 3 file: among those hosts, the one with the most pages in our recipe whose
                                      file has at most 40 lines and names GPTBot in its own group within its first 16 lines;
                                      its first 16 lines (e-mail addresses masked), and which names may fetch its front page
  work/robots_top_hosts.json          the hosts holding the most opted-out pages, and their share of the opted-out pages
usage: venv/bin/python robots_extra.py"""
import os, re, json, collections
import pyarrow.parquet as pq
from protego import Protego
H = os.path.expanduser("~/kb_data/data/l10"); R = f"{H}/robots"
docs = pq.read_table(f"{H}/work/robots_docs.parquet").to_pandas()
hosts = pq.read_table(f"{R}/hosts.parquet").to_pandas().set_index("host")
SHOW = ["CCBot", "*", "GPTBot", "ClaudeBot", "Google-Extended", "Applebot-Extended", "Bytespider", "Meta-ExternalAgent"]
def body(h):
    d = hosts.loc[h, "digest"]
    return open(f"{R}/bodies/{d}.txt", "rb").read().decode("utf-8", "replace") if d else None
pages = docs.groupby("host").size()
full = []
for h in docs[docs["no_GPTBot"]].host.unique():
    b = body(h)
    if b is None: continue
    rp = Protego.parse(b)
    if not rp.can_fetch(f"https://{h}/", "GPTBot"): full.append(h)
json.dump(sorted(full), open(f"{H}/work/robots_full_gptbot_hosts.json", "w"))
cand = []
for h in full:
    b = body(h); L = b.replace("\r\n", "\n").replace("\r", "\n").strip("\n").split("\n")
    if len(L) > 40: continue
    if not any(re.match(r"\s*user-agent\s*:\s*gptbot\s*$", l, re.I) for l in L[:16]): continue
    cand.append((-int(pages[h]), h, L))
cand.sort()
n, h, L = cand[0][0], cand[0][1], cand[0][2]
mask = lambda s: re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", "[e-mail]", s)
rp = Protego.parse(body(h))
ex = dict(host=h, pages=int(-n), date=str(hosts.loc[h, "fetch_time"])[:10], n_lines=len(L), lines=[mask(l) for l in L[:16]],
          verdicts=[dict(name=x, ok=bool(rp.can_fetch(f"https://{h}/", x))) for x in SHOW])
json.dump(ex, open(f"{H}/work/robots_example.json", "w"), indent=1)
out = docs[docs.out]; c = out.groupby("host").size().sort_values(ascending=False)
top = [dict(host=k, pages=int(v)) for k, v in c.head(10).items()]
share10 = float(c.head(10).sum() / len(out)); share_top1pct = float(c.head(max(1, len(c) // 100)).sum() / len(out))
line = (f"the 10 hosts with the most opted-out pages hold {100 * share10:.0f}% of them, and the top 1% of the {len(c):,} opted-out hosts "
        f"hold {100 * share_top1pct:.0f}%")
json.dump(dict(top=top, share10=share10, share_top1pct=share_top1pct, hosts=len(c), line=line), open(f"{H}/work/robots_top_hosts.json", "w"), indent=1)
print(json.dumps(ex, indent=1)); print(line); print(top)
