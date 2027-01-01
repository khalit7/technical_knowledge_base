"""Find one page's WAT record without downloading the whole WAT file (lesson 1).

The WAT file of a WARC lists one metadata record per WARC record, in the same order, and each WAT JSON names the
offset of its WARC record ("Container" -> "Offset"). Each record is its own gzip member, so any byte range can be
decoded from the first gzip header inside it. We bisect on that offset with small HTTP range requests (one at a time,
at most 40 requests of 1 MiB), then save the WAT records of our page (request, response, metadata).
usage: fetch_wat.py <wat path on data.commoncrawl.org> <warc offset of the response> <out.json>
"""
import gzip, io, json, sys, time, zlib, subprocess
URL = "https://data.commoncrawl.org/" + sys.argv[1]
TARGET = int(sys.argv[2]); OUT = sys.argv[3]
CHUNK = 1 << 20

def get(a, b):
    for k in range(6):
        r = subprocess.run(["curl", "-sS", "-f", "--max-time", "120", "-r", f"{a}-{b}", URL], capture_output=True)
        if r.returncode == 0: return r.stdout
        time.sleep(5 * 2 ** k)
    raise RuntimeError("range failed")

def records(buf):
    """Decode whole gzip members from the first gzip header in buf; yield (warc headers dict, json payload or None)."""
    i = buf.find(b"\x1f\x8b\x08")
    while 0 <= i < len(buf):
        d = zlib.decompressobj(31)
        try: raw = d.decompress(buf[i:])
        except zlib.error: i = buf.find(b"\x1f\x8b\x08", i + 1); continue
        if not d.eof: return
        used = len(buf) - i - len(d.unused_data)
        head, _, body = raw.partition(b"\r\n\r\n")
        h = {}
        for line in head.decode("utf-8", "replace").split("\r\n")[1:]:
            k, _, v = line.partition(":"); h[k.strip()] = v.strip()
        try: j = json.loads(body.decode("utf-8", "replace").strip()) if h.get("Content-Type") == "application/json" else None
        except ValueError: j = None
        yield h, j, raw
        i += used

def offset_at(pos):
    for h, j, _ in records(get(pos, pos + CHUNK - 1)):
        if j: return j["Container"]["Offset"] if isinstance(j["Container"]["Offset"], int) else int(j["Container"]["Offset"])
    return None

size = int(subprocess.run(["curl", "-sSI", URL], capture_output=True, text=True).stdout.lower().split("content-length:")[1].split()[0])
lo, hi, n = 0, size - CHUNK, 0
while hi - lo > CHUNK // 2 and n < 40:
    mid = (lo + hi) // 2; o = offset_at(mid); n += 1
    if o is None or int(o) > TARGET: hi = mid
    else: lo = mid
found = []
for pos in (lo, lo + CHUNK - 4096):
    for h, j, raw in records(get(pos, pos + CHUNK - 1)):
        if j and abs(int(j["Container"]["Offset"]) - TARGET) < 400000: found.append({"headers": h, "json": j, "bytes": len(raw)})
uniq = {f["headers"].get("WARC-Record-ID"): f for f in found}
json.dump({"url": URL, "wat_bytes": size, "requests": n + 3, "records": list(uniq.values())}, open(OUT, "w"), indent=1)
print(n + 3, "requests;", len(uniq), "records near offset", TARGET)
