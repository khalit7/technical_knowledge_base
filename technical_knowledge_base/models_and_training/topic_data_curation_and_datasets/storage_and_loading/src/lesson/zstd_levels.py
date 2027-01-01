"""Write and read times of zstd levels on the 20,000-document JSONL (one thread, best of 3; rough). Output: work/zstd_levels.json"""
import json, time, zstandard, sys
b = open("work/fmt20k/docs.jsonl", "rb").read(); out = {"bytes_in": len(b)}
for lv in (1, 3, 9, 19):
    tw, tr = [], []
    for _ in range(3):
        t = time.perf_counter(); c = zstandard.ZstdCompressor(level=lv).compress(b); tw.append(time.perf_counter() - t)
        t = time.perf_counter(); zstandard.ZstdDecompressor().decompress(c); tr.append(time.perf_counter() - t)
    out[lv] = {"bytes": len(c), "write_s": round(min(tw), 3), "read_s": round(min(tr), 3)}
    print(lv, out[lv], flush=True)
json.dump(out, open("work/zstd_levels.json", "w"), indent=1)
