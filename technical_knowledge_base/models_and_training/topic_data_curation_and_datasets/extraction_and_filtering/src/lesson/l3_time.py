"""Lesson 3: time per page of the two extractors on the same pages, one core, in one process.
Every 10th HTML page of the pool's WARC 0 (2,063 pages), in WARC order; for each page trafilatura (the world's
html_to_text, FineWeb's settings) then resiliparse (DCLM's call), both including the decoding of the bytes.
A shared machine (other jobs at low priority), so the times are rough: good for the ratio, not as a benchmark.
usage (world venv): python l3_time.py -> out/l3_time.json"""
import json, os, sys, time, statistics
from warcio.archiveiterator import ArchiveIterator
HERE = os.path.dirname(os.path.abspath(__file__)); TOPIC = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(TOPIC, "src", "world"))
from pipeline.extract import html_to_text
from resiliparse.parse.encoding import bytes_to_str, detect_encoding
from resiliparse.extract.html2text import extract_plain_text
W = os.path.expanduser("~/kb_data/data/world"); name = json.load(open(f"{W}/meta/pool_warcs.json"))[0]["warc"]
pages = []
with open(f"{W}/cc/warc_keep/{name}.warc.gz", "rb") as f:
    n = 0
    for r in ArchiveIterator(f):
        if r.rec_type != "response": continue
        body = r.content_stream().read()
        if r.rec_headers.get_header("WARC-Identified-Payload-Type") not in ("text/html", "application/xhtml+xml"): continue
        if n % 10 == 0: pages.append(body)
        n += 1
tt, tr = [], []
for b in pages:
    t0 = time.perf_counter(); html_to_text(b); tt.append(time.perf_counter() - t0)
    t0 = time.perf_counter(); extract_plain_text(bytes_to_str(b, detect_encoding(b)), main_content=True); tr.append(time.perf_counter() - t0)
ms = lambda xs: dict(mean=round(1000 * sum(xs) / len(xs), 2), median=round(1000 * statistics.median(xs), 2), total_s=round(sum(xs), 1))
out = dict(pages=len(pages), html_pages_in_warc=n, html_mb=round(sum(map(len, pages)) / 1e6, 1), trafilatura=ms(tt), resiliparse=ms(tr),
           ratio_mean=round(sum(tt) / sum(tr), 1), load=os.getloadavg()[0])
os.makedirs(os.path.join(HERE, "out"), exist_ok=True); json.dump(out, open(os.path.join(HERE, "out", "l3_time.json"), "w"), indent=1); print(out)
