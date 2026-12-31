"""Pass 2 of the opt-out measurement. From the index rows kept by index_pass.py, pick ONE robots.txt capture per host of
first_wet, and fetch each distinct body once (HTTP range request for one WARC record on data.commoncrawl.org).
Which capture, for host h:
  1. the rows whose URL is exactly http(s)://h/robots.txt;
  2. among those with HTTP status 200, the body (content digest) captured most often; ties: the latest capture;
  3. no 200 but a redirect (3xx) whose target is another host's /robots.txt: that host's choice by rule 2 (one hop);
  4. otherwise the host's class: '4xx' (no file: everything allowed, RFC 9309), '5xx' (server error), 'redirect-unresolved',
     'other', or 'none' (Common Crawl kept no capture for this host in the index).
Writes robots/hosts.parquet (host, class, digest, status, fetch_time, n_captures, n_digests) and robots/bodies/<digest>.txt.
Run under the download lock. usage: venv/bin/python robots_fetch.py [threads=4]"""
import os, sys, io, json, time, glob, collections, concurrent.futures as cf, urllib.request
from urllib.parse import urlsplit
import pyarrow as pa, pyarrow.parquet as pq, threading, urllib3
_tl = threading.local()
def pool():
    if not hasattr(_tl, 'p'): _tl.p = urllib3.PoolManager(maxsize=1, retries=False, timeout=urllib3.Timeout(connect=20, read=60))
    return _tl.p
from warcio.archiveiterator import ArchiveIterator
H = os.path.expanduser("~/kb_data/data/l10"); R = f"{H}/robots"; B = f"{R}/bodies"; os.makedirs(B, exist_ok=True)


def choose(rows):
    ok = [r for r in rows if r["fetch_status"] == 200]
    if not ok: return None
    cnt = collections.Counter(r["content_digest"] for r in ok)
    top = max(cnt.values()); cand = [r for r in ok if cnt[r["content_digest"]] == top]
    return max(cand, key=lambda r: r["fetch_time"]), len(cnt)


PACE = float(os.environ.get("PACE", "1.0"))   # seconds between one thread's requests: 4 threads, at most 4 requests a second
_gate = threading.Lock(); _pause_until = [0.0]
def fetch(r):
    out = f"{B}/{r['content_digest']}.txt"
    if os.path.exists(out): return 0
    a = int(r["warc_record_offset"]); b = a + int(r["warc_record_length"]) - 1
    for k in range(6):
        while time.time() < _pause_until[0]: time.sleep(5)
        t0 = time.time()
        try:
            resp = pool().request("GET", "https://data.commoncrawl.org/" + r["warc_filename"], headers={"Range": f"bytes={a}-{b}", "User-Agent": "kb-course-robots-measure/1.0"})
            if resp.status in (403, 429, 503):   # the server asks us to slow down: every thread pauses 10 minutes
                with _gate: _pause_until[0] = max(_pause_until[0], time.time() + 600)
                print(time.strftime("%H:%M"), "status", resp.status, "pausing 10 min", flush=True); continue
            if resp.status != 206: raise RuntimeError(f"status {resp.status}")
            data = resp.data; time.sleep(max(0, PACE - (time.time() - t0))); break
        except Exception as e:
            time.sleep(2 * 2 ** k)
    else:
        return -1   # failed after 6 tries (about 2 minutes of backoff); listed in fetch_failed.json, fetched by a re-run
    for rec in ArchiveIterator(io.BytesIO(data)):
        if rec.rec_type == "response":
            body = rec.content_stream().read(); open(out + ".part", "wb").write(body); os.replace(out + ".part", out); return len(body)
    raise RuntimeError("no response record")


if __name__ == "__main__":
    th = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    t = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob(f"{R}/idx/*.parquet"))]).to_pylist()
    by = collections.defaultdict(list)
    for r in t:
        u = urlsplit(r["url"])
        if u.path == "/robots.txt" and not u.query: by[r["url_host_name"]].append(r)
    hosts = sorted(set(pq.read_table(f"{H}/work/first_wet_docs.parquet", columns=["host"]).column(0).to_pylist()))
    res, need = [], {}
    for h in hosts:
        rows = by.get(h, [])
        c = choose(rows)
        cls, pick, nd = None, None, 0
        if c: cls, pick, nd = "200", c[0], c[1]
        elif rows:
            tgt = [urlsplit(r["fetch_redirect"]).hostname for r in rows if r["fetch_status"] in (301, 302, 303, 307, 308) and r["fetch_redirect"]
                   and urlsplit(r["fetch_redirect"]).path == "/robots.txt"]
            tgt = [x for x in tgt if x and x != h]
            c2 = choose(by.get(tgt[0], [])) if tgt else None
            if c2: cls, pick, nd = "200-via-redirect", c2[0], c2[1]
            else:
                st = collections.Counter(str(r["fetch_status"])[0] for r in rows)
                cls = "4xx" if st["4"] else ("5xx" if st["5"] else ("redirect-unresolved" if st["3"] else "other"))
        else: cls = "none"
        if pick: need[pick["content_digest"]] = pick
        res.append(dict(host=h, cls=cls, digest=pick["content_digest"] if pick else None, mime=pick["content_mime_detected"] if pick else None,
                        fetch_time=str(pick["fetch_time"]) if pick else None, n_captures=len(rows), n_digests=nd))
    pq.write_table(pa.Table.from_pylist(res), f"{R}/hosts.parquet")
    import random
    order = [x["host"] for x in res if x["digest"]]; random.Random(0).shuffle(order)
    json.dump(order, open(f"{R}/host_order.json", "w"))   # fetch order: a prefix of it is a uniform random sample of the hosts with a file
    dig = {x["host"]: x["digest"] for x in res}
    need = {d: need[d] for d in dict.fromkeys(dig[h] for h in order)}
    print(json.dumps(collections.Counter(r["cls"] for r in res)), "distinct bodies", len(need), flush=True)
    for rnd in range(3):   # a failed body is retried in up to two more rounds, after a pause
        todo = [r for d, r in need.items() if not os.path.exists(f"{B}/{d}.txt")]; done = 0; failed = []
        with cf.ThreadPoolExecutor(th) as ex:
            for r, n in zip(todo, ex.map(fetch, todo)):
                done += 1
                if n == -1: failed.append(r["content_digest"])
                if done % 2000 == 0: print(time.strftime("%H:%M"), "round", rnd, done, len(todo), "failed", len(failed), flush=True)
        json.dump(failed, open(f"{R}/fetch_failed.json", "w"))
        if not failed: break
        time.sleep(300)
    print("DONE", len(need), "failed", len(failed))
