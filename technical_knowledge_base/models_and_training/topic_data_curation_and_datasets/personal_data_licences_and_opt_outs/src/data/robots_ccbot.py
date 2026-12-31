"""Also: the pages refused under * (how many CCBot was still allowed, by a group naming it), and the upper bound of the opted-out
share if both the unresolved redirects and the hosts with no capture counted as refusing.
The opted-out pages that refuse CCBot itself yet are in the crawl: how many are server-error pages, and how many sit on
hosts whose robots.txt had more than one version during the crawl. From work/robots_docs.parquet. Also counts the fetched
files that end lines with a bare carriage return (no line feed). -> work/robots_ccbot.json"""
import os, json
import pyarrow.parquet as pq
H = os.path.expanduser("~/kb_data/data/l10")
d = pq.read_table(f"{H}/work/robots_docs.parquet").to_pandas(); h = pq.read_table(f"{H}/robots/hosts.parquet").to_pandas().set_index("host")
c = d[d.out & d.no_CCBot]; o = c[c.cls != "5xx"]; nd = o.host.map(h.n_digests)
out = dict(pages=len(c), server_error=int((c.cls == "5xx").sum()), other=len(o), other_multi_version=int((nd > 1).sum()), other_single_version=int((nd <= 1).sum()))
import glob
st = d[d["no_*"]]; nc = d[d.cls == "none"]; rd = d[d.cls == "redirect-unresolved"]
out.update(star_pages=len(st), star_ccbot_refused=int(st.no_CCBot.sum()), star_ccbot_allowed=int((~st.no_CCBot).sum()),
           nocap_pages=len(nc), nocap_tok_pct=round(100 * nc.tokens.sum() / d.tokens.sum(), 2),
           upper_all_pct=round(100 * (int(d.out.sum()) + len(rd) + len(nc)) / len(d), 1))
out["bare_cr_files"] = sum(1 for f in glob.glob(f"{H}/robots/bodies/*.txt") if (lambda b: b"\r" in b and b"\n" not in b)(open(f, "rb").read()))
json.dump(out, open(f"{H}/work/robots_ccbot.json", "w"), indent=1); print(out)
