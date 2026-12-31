"""Pass 3 of the opt-out measurement: label every page of first_wet, with RFC 9309 group matching.
For each page: its host's class (robots/hosts.parquet).
- 200 or 200-via-redirect with a body that is a robots.txt: parsed by protego 0.3.1 for its groups and rules (path matching,
  longest match, same-name groups merged), but the GROUP is chosen here as RFC 9309 section 2.2.1 says: a group applies to
  a crawler when its user-agent value equals the crawler's product token, case-insensitive ("GPTBot/1.0" in a file is read
  as its token "gptbot"); if no group names the crawler, the "*" group; if none, everything is allowed. Several groups
  naming the same crawler are combined. protego itself picks the group whose name is a SUBSTRING of the crawler's name
  ("bot" applies to GPTBot, CCBot and AI2Bot), the first version of this lesson (robots_label_protego.py).
  User-agent values with a wildcard ("Claude*") are not RFC 9309: counted (files, pages), not applied.
- 4xx ("unavailable"): everything allowed (RFC 9309 2.3.1.3). 5xx ("unreachable"): everything disallowed (2.3.1.4).
- redirect-unresolved (the capture redirected somewhere we could not follow), none (no capture), other: allowed, a choice,
  not the standard; their pages and tokens are counted so the other choice can be read off.
For Fan et al.'s 13 AI crawler names and "*" (arXiv 2504.06219v2, Appendix B). A page is OPTED OUT if any of the 14 is
disallowed. Writes work/robots_docs.parquet and work/robots_summary.json (with the protego counts beside, for the table).
usage: venv/bin/python robots_label.py"""
import os, re, json, fnmatch, collections
import pyarrow as pa, pyarrow.parquet as pq
from protego import Protego
H = os.path.expanduser("~/kb_data/data/l10"); R = f"{H}/robots"
NAMES = ["AI2Bot", "Applebot-Extended", "Bytespider", "CCBot", "CCBot/2.0", "CCBot/1.0", "ClaudeBot", "cohere-training-data-crawler",
         "Diffbot", "Meta-ExternalAgent", "Google-Extended", "GPTBot", "PanguBot", "*"]
TOKEN = re.compile(r"[a-z_\-]+")
def token(s):
    s = s.strip().lower()
    if s == "*": return "*"
    m = TOKEN.match(s); return m.group(0) if m else s
TOK = {n: token(n) for n in NAMES}
UA_LINE = re.compile(r"^\s*user[-_ ]?agent\s*:\s*([^#]*)", re.I)   # matched per line; lines split on \r\n, \r or \n (RFC 9309 allows a bare CR)
hosts = {r["host"]: r for r in pq.read_table(f"{R}/hosts.parquet").to_pylist()}
docs = pq.read_table(f"{H}/work/first_wet_docs.parquet").to_pylist()
bad = collections.Counter(); cache = {}


def parse(dig):
    """-> None (not a robots.txt) or dict(chosen: name -> rule set or None, versioned: names, wild: names)."""
    if dig in cache: return cache[dig]
    txt = open(f"{R}/bodies/{dig}.txt", "rb").read().decode("utf-8", "replace")
    if "<html" in txt[:2000].lower() or "<!doctype html" in txt[:2000].lower(): cache[dig] = None; return None
    try: rp = Protego.parse(txt)
    except Exception: bad["parse_error"] += 1; cache[dig] = None; return None
    literal = {m.group(1).strip().lower() for m in (UA_LINE.match(l) for l in re.split(r"\r\n|\r|\n", txt)) if m}
    wild = {v for v in literal if v != "*" and "*" in v}
    plain = literal - wild
    sets = rp._user_agents
    chosen, versioned, wildhit = {}, set(), set()
    for n in NAMES:
        t = TOK[n]
        if t == "*": chosen[n] = sets.get("*"); continue
        keys = [k for k in sets if k in plain and token(k) == t]
        versioned |= {n for k in keys if k != t}
        if any(fnmatch.fnmatch(t, w) for w in wild): wildhit.add(n)
        if not keys: chosen[n] = sets.get("*")
        elif len(keys) == 1: chosen[n] = sets[keys[0]]
        else:
            m = [sets[k] for k in keys]
            rs = type(m[0])(rp); rs.user_agent = t; rs._rules = [r for x in m for r in x._rules]; rs.finalize_rules(); chosen[n] = rs
    cache[dig] = dict(chosen=chosen, versioned=versioned, wild=wildhit); return cache[dig]


rows = []; files_versioned = set(); files_wild = set()
for d in docs:
    h = hosts[d["host"]]; cls = h["cls"]; flags = {n: False for n in NAMES}; p = None
    if cls == "5xx": flags = {n: True for n in NAMES}
    elif h["digest"]:
        p = parse(h["digest"])
        if p is None: cls = cls + "-not-robots"
        else:
            for n in NAMES:
                rs = p["chosen"][n]; flags[n] = bool(rs is not None and not rs.can_fetch(d["url"]))
            if p["versioned"]: files_versioned.add(h["digest"])
            if p["wild"]: files_wild.add(h["digest"])
    rows.append(dict(doc=d["doc"], host=d["host"], tokens=d["tokens"], cls=cls, out=any(flags.values()),
                     versioned=bool(p and p["versioned"]), wild=bool(p and p["wild"]), **{"no_" + n: v for n, v in flags.items()}))
pq.write_table(pa.Table.from_pylist(rows), f"{H}/work/robots_docs.parquet")
T = sum(r["tokens"] for r in rows); out = [r for r in rows if r["out"]]
hc = collections.Counter(h["cls"] for h in hosts.values()); pc = collections.Counter(r["cls"] for r in rows)
def cnt(f):
    s = [r for r in rows if f(r)]; return dict(pages=len(s), tokens=sum(r["tokens"] for r in s), hosts=len({r["host"] for r in s}))
old = json.load(open(f"{H}/work/robots_summary_protego.json"))
oldout = dict(zip(*[pq.read_table(f"{H}/work/robots_docs_protego.parquet", columns=["doc", "out"]).column(i).to_pylist() for i in (0, 1)]))
summ = dict(pages=len(rows), tokens=T, hosts=len(hosts), host_classes=dict(hc), page_classes=dict(pc),
            bodies=len({h["digest"] for h in hosts.values() if h["digest"]}),
            pages_out=len(out), tokens_out=sum(r["tokens"] for r in out), hosts_out=len({r["host"] for r in out}),
            per_name_pages={n: sum(r["no_" + n] for r in rows) for n in NAMES},
            per_name_tokens={n: sum(r["tokens"] for r in rows if r["no_" + n]) for n in NAMES},
            # CCBot obeys its own group if one names it, otherwise *: opted-out pages that CCBot itself was allowed to fetch
            out_ccbot_allowed=cnt(lambda r: r["out"] and not r["no_CCBot"]), out_ccbot_disallowed=cnt(lambda r: r["out"] and r["no_CCBot"]),
            server_error=cnt(lambda r: r["cls"] == "5xx"), redirect_unresolved=cnt(lambda r: r["cls"] == "redirect-unresolved"),
            no_capture=cnt(lambda r: r["cls"] in ("none", "other")), not_robots=cnt(lambda r: r["cls"].endswith("-not-robots")),
            versioned_files=len(files_versioned), versioned_pages=cnt(lambda r: r["versioned"]),
            wildcard_files=len(files_wild), wildcard_pages=cnt(lambda r: r["wild"]),
            multi_body_hosts=sum(1 for h in hosts.values() if (h.get("n_digests") or 0) > 1),
            multi_body_pages=cnt(lambda r: (hosts[r["host"]].get("n_digests") or 0) > 1),
            protego=dict(pages_out=old["pages_out"], tokens_out=old["tokens_out"], hosts_out=old["hosts_out"], per_name_pages=old["per_name_pages"]),
            changed=dict(protego_only=sum(1 for r in rows if oldout[r["doc"]] and not r["out"]),
                         rfc_only=sum(1 for r in rows if r["out"] and not oldout[r["doc"]]),
                         rfc_only_5xx=sum(1 for r in rows if r["out"] and not oldout[r["doc"]] and r["cls"] == "5xx")),
            parse=dict(bad))
json.dump(summ, open(f"{H}/work/robots_summary.json", "w"), indent=1); print(json.dumps(summ, indent=1))
