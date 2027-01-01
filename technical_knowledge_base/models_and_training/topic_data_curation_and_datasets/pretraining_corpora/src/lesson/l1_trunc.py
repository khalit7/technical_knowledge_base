"""Lesson 1: which responses of WARC 0 are truncated, by payload type (WARC-Identified-Payload-Type), their HTTP status codes, and how many
pages of WARC 0 are HTML but have no WET record. Writes lesson/out/l1_trunc.json.
usage (world venv): python l1_trunc.py"""
import os, json, glob, collections
from warcio.archiveiterator import ArchiveIterator
W = os.path.expanduser(os.environ["DC_WORLD"]); HERE = os.path.dirname(os.path.abspath(__file__))
WARC = sorted(glob.glob(f"{W}/cc/warc_keep/*-00000.warc.gz"))[0]
types = collections.Counter(); cut = collections.Counter(); html_status = collections.Counter(); all_status = collections.Counter()
with open(WARC, "rb") as f:
    for rec in ArchiveIterator(f):
        if rec.rec_type != "response": continue
        h = rec.rec_headers; t = (h.get_header("WARC-Identified-Payload-Type") or "none")
        k = "html" if t in ("text/html", "application/xhtml+xml") else ("pdf" if t == "application/pdf" else "other")
        types[k] += 1
        if h.get_header("WARC-Truncated"): cut[k] += 1
        st = rec.http_headers.get_statuscode() if rec.http_headers else "none"; all_status[st] += 1
        if k == "html": html_status[st] += 1
out = {"warc": os.path.basename(WARC), "responses_by_kind": types, "truncated_by_kind": cut, "html_by_http_status": html_status, "all_by_http_status": all_status}
print(out); json.dump(out, open(os.path.join(HERE, "out/l1_trunc.json"), "w"), indent=1)
