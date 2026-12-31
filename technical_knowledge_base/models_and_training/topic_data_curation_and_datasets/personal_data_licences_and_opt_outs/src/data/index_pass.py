"""Pass 1 of the opt-out measurement: Common Crawl's columnar index, subset robotstxt, of CC-MAIN-2024-30 (300 parquet
files, about 14.6 GB in all). Each file is downloaded, the rows whose host is one of first_wet's hosts (or its www./bare
variant, for redirects) are kept, and the file is deleted. Output: robots/idx/<n>.parquet (small), robots/idx/manifest.json
(file, bytes, sha256, rows, kept). Run under the download lock. usage: index_pass.py [parallel=3]"""
import os, sys, json, gzip, hashlib, time, subprocess, concurrent.futures as cf
import pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc
H = os.path.expanduser("~/kb_data/data/l10")
OUT = f"{H}/robots/idx"; TMP = f"{H}/robots/tmp"; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
hosts = set(pq.read_table(f"{H}/work/first_wet_docs.parquet", columns=["host"]).column(0).to_pylist())
want = set(hosts)
for h in hosts:
    want.add(h[4:] if h.startswith("www.") else "www." + h)
want = pa.array(sorted(want))
paths = [p for p in gzip.decompress(open(f"{H}/robots/cc-index-table.paths.gz", "rb").read()).decode().split() if "subset=robotstxt" in p]
assert len(paths) == 300, len(paths)
COLS = ["url", "url_host_name", "fetch_status", "fetch_time", "fetch_redirect", "content_digest", "content_mime_detected",
        "warc_filename", "warc_record_offset", "warc_record_length"]


def one(i):
    out = f"{OUT}/{i:03d}.parquet"
    if os.path.exists(out): return None
    tmp = f"{TMP}/{i:03d}.parquet"
    for k in range(6):
        r = subprocess.run(["curl", "-sS", "--fail", "-o", tmp, "https://data.commoncrawl.org/" + paths[i]])
        if r.returncode == 0: break
        time.sleep(5 * 2 ** k)
    else:
        raise RuntimeError(f"download failed {paths[i]}")
    sha = hashlib.sha256(open(tmp, "rb").read()).hexdigest(); nbytes = os.path.getsize(tmp)
    t = pq.read_table(tmp, columns=COLS)
    k = t.filter(pc.is_in(t.column("url_host_name"), value_set=want))
    pq.write_table(k, out + ".part"); os.replace(out + ".part", out); os.remove(tmp)
    return dict(i=i, file=paths[i], bytes=nbytes, sha256=sha, rows=t.num_rows, kept=k.num_rows)


if __name__ == "__main__":
    par = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    man_p = f"{OUT}/manifest.json"; man = json.load(open(man_p)) if os.path.exists(man_p) else {}
    with cf.ThreadPoolExecutor(par) as ex:
        for r in ex.map(one, range(300)):
            if r: man[str(r["i"])] = r; json.dump(man, open(man_p, "w")); print(time.strftime("%H:%M"), r["i"], r["rows"], r["kept"], flush=True)
    assert len([f for f in os.listdir(OUT) if f.endswith(".parquet")]) == 300
    print("DONE", sum(v["rows"] for v in man.values()), sum(v["kept"] for v in man.values()))
