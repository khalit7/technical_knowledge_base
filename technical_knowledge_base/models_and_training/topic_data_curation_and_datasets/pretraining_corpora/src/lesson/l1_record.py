"""Lesson 1: one real page of the pool, three ways (WARC, WAT, WET), and what one WARC file holds.

Reads the pool's WARC 0 (kept whole by the world, $DC_WORLD/cc/warc_keep), the WAT records found by fetch_wat.py,
and the page's WET record (one HTTP range request, cached). Writes lesson/out/l1_record.json for the page build.
Personal data: the page's support e-mail address is masked; nothing else on it names a person.
usage (world venv): python l1_record.py <work dir with wat_near.json>
"""
import collections, gzip, io, json, os, re, subprocess, sys, zlib
from warcio.archiveiterator import ArchiveIterator
W = os.path.expanduser(os.environ["DC_WORLD"])
WORK = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
POOL = json.load(open(os.path.join(W, "meta/pool_warcs.json")))[0]
WARC = os.path.join(W, "cc/warc_keep", POOL["warc"] + ".warc.gz")
DOC, RESP_OFF, WET_OFF = 11998, 374258181, 37709338
def MASK(s):
    s = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", "[e-mail masked]", s)
    return re.sub(r"\+\d[\d ()\-]{6,}\d", "[phone masked]", s)

def head_text(rec):
    return "\r\n".join([rec.rec_headers.protocol] + [f"{k}: {v}" for k, v in rec.rec_headers.headers])

# 1. the three WARC records of the capture (request, response, metadata), read at their offsets
caps = {}
with open(WARC, "rb") as f:
    f.seek(RESP_OFF - 529)  # the request record starts 529 bytes earlier (WAT 'Container' offsets)
    it = ArchiveIterator(f)
    for rec in it:
        t = rec.rec_type
        body = rec.content_stream().read()
        d = {"offset": it.get_record_offset(), "warc_headers": head_text(rec), "block_bytes": int(rec.rec_headers.get_header("Content-Length"))}
        if rec.http_headers is not None:
            d["http_headers"] = rec.http_headers.to_str().strip()
        d["payload_bytes"] = len(body); d["payload_head"] = MASK(body[:6000].decode("utf-8", "replace"))
        if t == "metadata": d["payload_head"] = body.decode("utf-8", "replace")
        caps[t] = d
        if t == "metadata": break
assert caps["response"]["warc_headers"].find("teachinghow2s.com/learn/course/into-practice/meetings") > 0, "wrong record"
html = None
with open(WARC, "rb") as f:
    f.seek(RESP_OFF); rec = next(iter(ArchiveIterator(f))); html = rec.content_stream().read()
caps["response"]["html_lines"] = html.count(b"\n") + 1
caps["response"]["html_tags"] = len(re.findall(rb"<[a-zA-Z]", html))
caps["response"]["html_script_bytes"] = sum(len(m) for m in re.findall(rb"<script.*?</script>", html, re.S))
caps["response"]["html_style_bytes"] = sum(len(m) for m in re.findall(rb"<style.*?</style>", html, re.S))
caps["response"]["compressed_record_bytes"] = 374265906 - RESP_OFF

# 2. the WAT records of the same capture
wat = json.load(open(os.path.join(WORK, "wat_near.json")))
watrec = {}
for r in wat["records"]:
    j = r["json"]; o = int(j["Container"]["Offset"])
    if o in (RESP_OFF - 529, RESP_OFF, 374265906):
        typ = j["Envelope"]["WARC-Header-Metadata"]["WARC-Type"]
        watrec[typ] = {"warc_offset": o, "bytes": r["bytes"], "headers": r["headers"], "json": j}
assert set(watrec) == {"request", "response", "metadata"}, watrec.keys()
resp = watrec["response"]["json"]
links = resp["Envelope"]["Payload-Metadata"]["HTTP-Response-Metadata"]["HTML-Metadata"].get("Links", [])
watrec["response"]["n_links"] = len(links)

# 3. the WET record (one range request, cached in WORK)
wet_path = POOL["wet_path"]; cache = os.path.join(WORK, "wet_rec.bin")
if not os.path.exists(cache):
    subprocess.run(["curl", "-sS", "-f", "-r", f"{WET_OFF}-{WET_OFF + 80000}", "-o", cache,
                    "https://data.commoncrawl.org/" + wet_path], check=True)
d = zlib.decompressobj(31); raw = d.decompress(open(cache, "rb").read()); assert d.eof
wh, _, wt = raw.partition(b"\r\n\r\n")
wet = {"offset": WET_OFF, "compressed_bytes": open(cache, "rb").read().__len__() - len(d.unused_data),
       "headers": wh.decode(), "text": MASK(wt.decode("utf-8").rstrip("\r\n")), "text_bytes": len(wt.rstrip(b"\r\n"))}

# 4. what the whole WARC file holds: records by type, truncated responses, sizes
types, trunc, sizes, mime = collections.Counter(), collections.Counter(), [], collections.Counter()
html_bytes = 0
with open(WARC, "rb") as f:
    for rec in ArchiveIterator(f):
        types[rec.rec_type] += 1
        if rec.rec_type != "response": continue
        n = int(rec.rec_headers.get_header("Content-Length")); sizes.append(n)
        tr = rec.rec_headers.get_header("WARC-Truncated")
        if tr: trunc[tr] += 1
        mime[(rec.rec_headers.get_header("WARC-Identified-Payload-Type") or "?").split(";")[0]] += 1
sizes.sort()
stats = {"warc_file": POOL["warc"], "warc_compressed_bytes": os.path.getsize(WARC),
         "records": dict(types), "responses": len(sizes), "truncated": dict(trunc),
         "truncated_total": sum(trunc.values()), "response_block_bytes_total": sum(sizes),
         "response_block_bytes_median": sizes[len(sizes) // 2], "payload_types_top": mime.most_common(8),
         "wet_compressed_bytes": int(subprocess.run(["curl", "-sSI", "https://data.commoncrawl.org/" + wet_path],
                                    capture_output=True, text=True).stdout.lower().split("content-length:")[1].split()[0]),
         "wat_compressed_bytes": wat["wat_bytes"]}
# 5. the WET text line by line, each line marked by reading the page (one reader; every line is shown on the page)
KINDS = [("title", [0]), ("cookie notice", [1, 2]), ("menu", list(range(3, 31))), ("site banner", [31]),
         ("headings", [32, 33, 34, 35]), ("page text", list(range(36, 56))), ("links to other pages", list(range(56, 77))),
         ("footer", list(range(77, 93)))]
lines = wet["text"].split("\n"); assert len(lines) == 93, len(lines)
kind_of = {i: k for k, ii in KINDS for i in ii}; assert sorted(kind_of) == list(range(93))
wet["lines"] = [[kind_of[i], l] for i, l in enumerate(lines)]
wet["kinds"] = {k: {"lines": len(ii), "bytes": sum(len(lines[i].encode()) + 1 for i in ii)} for k, ii in KINDS}
out = {"doc": DOC, "capture": caps, "wat": watrec, "wet": wet, "warc0": stats}
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
txt = MASK(json.dumps(out, indent=1, ensure_ascii=True))   # escaped: the page text holds a long dash
txt = re.sub(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", "[server IP left out]", txt)   # the server's address, kept out of src/
open(os.path.join(HERE, "out", "l1_record.json"), "w").write(txt)
print(json.dumps(stats, indent=1))
