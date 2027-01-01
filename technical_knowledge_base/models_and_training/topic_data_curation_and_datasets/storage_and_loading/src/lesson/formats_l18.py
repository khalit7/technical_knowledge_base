"""Lesson 18: the same documents written in the formats the lesson teaches, on this machine, with sizes (deterministic)
and rough read timings (one thread, nice 15, files in the page cache, best of 3).
Documents: the first N FineWeb rows of the pool (FineWeb v1.4.0's own rows whose WARC is one of the pool's 200, in the
file's order, all nine columns), i.e. the first N documents of sparrow's token file tok/fineweb (same order).
Also: FineWeb's own Parquet file read by its footer (row groups, column chunks, statistics, a filter that skips row groups),
and the 16-bit trap with Qwen3's tokenizer.
usage: DC_WORLD=~/kb_data/data/l18/w python -B formats_l18.py N <workdir> <out.json>"""
import gzip, json, os, shutil, sys, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, pyarrow.feather as feather, pyarrow.compute as pc, zstandard
from docmask import W
import world, tokenizer as TK

N, work, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
P = lambda n: os.path.join(work, n)
FW = world.path("curated", "fineweb_2024-30_000_00000.parquet")
warcs = {w["warc"] + ".warc.gz" for w in world.warcs()[:200]}
f = pq.ParquetFile(FW); parts, have = [], 0
for rg in range(f.metadata.num_row_groups):
    t = f.read_row_group(rg)
    keep = np.array([fp.rsplit("/", 1)[-1] in warcs for fp in t.column("file_path").to_pylist()])
    if keep.any():
        t = t.filter(pa.array(keep)); parts.append(t); have += t.num_rows
    if have >= N: break
tab = pa.concat_tables(parts).slice(0, N)
rows = tab.to_pylist()
# sparrow tokens of the same documents: the first N documents of tok/fineweb (same rows, same order); check on 50
tok = np.memmap(world.path("tok", "fineweb") + ".bin", dtype=np.uint16, mode="r")
st = np.fromfile(world.path("tok", "fineweb") + ".idx", dtype=np.int64)
tk = TK.load()
for i in range(0, N, N // 50):
    assert tk.encode(rows[i]["text"]).ids + [0] == tok[st[i]:st[i + 1]].tolist(), f"row {i} is not token-file doc {i}"
n_tok = int(st[N] - st[0])
res = {"n_docs": N, "sparrow_tokens": n_tok, "text_bytes": sum(len(r["text"].encode()) for r in rows), "sizes": {}, "read": {}}
size = lambda p: os.path.getsize(p)

# ---------------------------------------------------------------- sizes
jl = "".join(json.dumps(r, ensure_ascii=False, default=str) + "\n" for r in rows).encode()
open(P("docs.jsonl"), "wb").write(jl); res["sizes"]["jsonl"] = size(P("docs.jsonl"))
with gzip.open(P("docs.jsonl.gz"), "wb", compresslevel=6) as g: g.write(jl)
res["sizes"]["jsonl_gzip6"] = size(P("docs.jsonl.gz"))
for lv in (3, 19):
    open(P(f"docs.jsonl.zst{lv}"), "wb").write(zstandard.ZstdCompressor(level=lv).compress(jl))
    res["sizes"][f"jsonl_zstd{lv}"] = size(P(f"docs.jsonl.zst{lv}"))
pq.write_table(tab, P("docs.snappy.parquet"), compression="snappy"); res["sizes"]["parquet_snappy"] = size(P("docs.snappy.parquet"))
for lv in (3, 19):
    pq.write_table(tab, P(f"docs.zstd{lv}.parquet"), compression="zstd", compression_level=lv, row_group_size=1000)
    res["sizes"][f"parquet_zstd{lv}"] = size(P(f"docs.zstd{lv}.parquet"))
feather.write_feather(tab, P("docs.arrow"), compression="uncompressed"); res["sizes"]["arrow_uncompressed"] = size(P("docs.arrow"))
ids = np.asarray(tok[st[0]:st[N]]); ids.tofile(P("docs.bin")); (st[:N + 1] - st[0]).astype(np.int64).tofile(P("docs.idx"))
res["sizes"]["token_file_uint16"] = size(P("docs.bin")); res["sizes"]["token_index_int64"] = size(P("docs.idx"))
md = pq.ParquetFile(P("docs.zstd3.parquet")).metadata
cols = {}
for g_ in range(md.num_row_groups):
    for c in range(md.num_columns):
        cc = md.row_group(g_).column(c); cols[cc.path_in_schema] = cols.get(cc.path_in_schema, 0) + cc.total_compressed_size
res["parquet_zstd3_columns"] = cols; res["parquet_zstd3_row_groups"] = md.num_row_groups; res["parquet_zstd3_footer"] = md.serialized_size

# ---------------------------------------------------------------- read timings (rough)
def best(fn, k=3):
    ts = []
    for _ in range(k):
        t = time.perf_counter(); v = fn(); ts.append(time.perf_counter() - t)
    return min(ts), v
rng = random.Random(0); pick = sorted(rng.sample(range(N), 200))

def jsonl_all():
    d = zstandard.ZstdDecompressor().stream_reader(open(P("docs.jsonl.zst3"), "rb"))
    import io
    return sum(len(json.loads(l)["text"]) for l in io.TextIOWrapper(d, encoding="utf-8"))
def jsonl_scores():
    d = zstandard.ZstdDecompressor().stream_reader(open(P("docs.jsonl.zst3"), "rb"))
    import io
    return sum(json.loads(l)["language_score"] > 0.9 for l in io.TextIOWrapper(d, encoding="utf-8"))
def jsonl_pick():
    d = zstandard.ZstdDecompressor().stream_reader(open(P("docs.jsonl.zst3"), "rb"))
    import io
    want, got = set(pick), 0
    for i, l in enumerate(io.TextIOWrapper(d, encoding="utf-8")):
        if i in want: got += len(json.loads(l)["text"])
        if i >= pick[-1]: break
    return got
def pq_all(): return sum(len(x) for x in pq.read_table(P("docs.zstd3.parquet"), columns=["text"]).column(0).to_pylist())
def pq_scores(): return int(pc.sum(pc.greater(pq.read_table(P("docs.zstd3.parquet"), columns=["language_score"]).column(0), 0.9)).as_py())
def pq_pick():
    pf = pq.ParquetFile(P("docs.zstd3.parquet")); got = 0
    for rg in sorted({i // 1000 for i in pick}):
        col = pf.read_row_group(rg, columns=["text"]).column(0)
        got += sum(len(col[i - rg * 1000].as_py()) for i in pick if i // 1000 == rg)
    return got
def arrow_pick():
    t = feather.read_table(P("docs.arrow"), memory_map=True)
    return sum(len(x) for x in t.column("text").take(pa.array(pick)).to_pylist())
def arrow_open(): return feather.read_table(P("docs.arrow"), memory_map=True).num_rows
def bin_pick():
    a = np.memmap(P("docs.bin"), dtype=np.uint16, mode="r"); ix = np.fromfile(P("docs.idx"), dtype=np.int64)
    return sum(int(np.array(a[ix[i]:ix[i + 1]]).astype(np.int64).sum()) for i in pick)   # copy the ids, as a reader must
def bin_windows():
    a = np.memmap(P("docs.bin"), dtype=np.uint16, mode="r"); r = np.random.default_rng(0)
    s = r.integers(0, len(a) - 1025, 32 * 100)
    return int(np.stack([a[i:i + 1025] for i in s]).astype(np.int64).sum())   # copy all 3,200 x 1,025 ids
for name, fn in [("jsonl_zstd_read_all_text", jsonl_all), ("jsonl_zstd_count_score_over_0.9", jsonl_scores), ("jsonl_zstd_fetch_200_random", jsonl_pick),
                 ("parquet_read_text_column", pq_all), ("parquet_count_score_over_0.9", pq_scores), ("parquet_fetch_200_random", pq_pick),
                 ("arrow_mmap_open", arrow_open), ("arrow_mmap_fetch_200_random", arrow_pick),
                 ("token_file_fetch_200_random_docs", bin_pick), ("token_file_3200_random_windows_1025", bin_windows)]:
    t, v = best(fn); res["read"][name] = {"seconds": round(t, 5), "value": int(v)}
    print(name, round(t, 5), v, flush=True)
assert res["read"]["jsonl_zstd_count_score_over_0.9"]["value"] == res["read"]["parquet_count_score_over_0.9"]["value"]
assert res["read"]["jsonl_zstd_fetch_200_random"]["value"] == res["read"]["parquet_fetch_200_random"]["value"] == res["read"]["arrow_mmap_fetch_200_random"]["value"]

# ---------------------------------------------------------------- FineWeb's own file, by its footer
fm = f.metadata; tot = {}
for g_ in range(fm.num_row_groups):
    for c in range(fm.num_columns):
        cc = fm.row_group(g_).column(c); tot[cc.path_in_schema] = tot.get(cc.path_in_schema, 0) + cc.total_compressed_size
one = sorted(warcs)[0]
fp_full = [x for x in pq.read_table(FW, columns=["file_path"]).column(0).unique().to_pylist() if x.endswith(one)][0]
t0 = time.perf_counter(); sel = pq.read_table(FW, columns=["url"], filters=[("file_path", "=", fp_full)]); t_f = time.perf_counter() - t0
rgs = [g_ for g_ in range(fm.num_row_groups) if fm.row_group(g_).column(5).statistics.min <= fp_full <= fm.row_group(g_).column(5).statistics.max]
res["fineweb_file"] = {"bytes": os.path.getsize(FW), "rows": fm.num_rows, "row_groups": fm.num_row_groups, "columns": fm.num_columns,
                       "footer_bytes": fm.serialized_size, "column_bytes": tot, "rows_per_group_min": min(fm.row_group(g_).num_rows for g_ in range(fm.num_row_groups)),
                       "rows_per_group_max": max(fm.row_group(g_).num_rows for g_ in range(fm.num_row_groups)), "created_by": fm.created_by,
                       "filter_one_warc": {"rows": sel.num_rows, "row_groups_whose_stats_allow_it": len(rgs), "seconds_rough": round(t_f, 3)}}

# ---------------------------------------------------------------- the 16-bit trap with Qwen3's tokenizer
from tokenizers import Tokenizer
QW = os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen3-Embedding-0.6B/snapshots/97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3/tokenizer.json")
q = Tokenizer.from_file(QW); M = 2000
enc = [q.encode(r["text"], add_special_tokens=False).ids for r in rows[:M]]   # no end token appended (the embedding model's post-processor adds one)
big = [sum(i >= 65536 for i in e) for e in enc]
ex = next(k for k, b in enumerate(big) if b)
e = enc[ex]; j = next(k for k, i in enumerate(e) if i >= 65536)
win = e[max(0, j - 3): j + 3]
res["qwen3_uint16"] = {"tokenizer": "Qwen/Qwen3-Embedding-0.6B tokenizer.json, revision 97b0c614", "vocab_size": q.get_vocab_size(),
                       "docs": M, "tokens": sum(map(len, enc)), "tokens_ge_65536": sum(big), "docs_with_one_or_more": sum(b > 0 for b in big),
                       "max_id": max(max(x) for x in enc if x),
                       "sparrow_max_id": int(np.asarray(tok[st[0]:st[M]]).max()), "sparrow_vocab": tk.get_vocab_size(),
                       "example": {"doc_index": ex, "ids": win, "ids_as_uint16": [i % 65536 for i in win],
                                   "text": q.decode(win), "text_after_uint16": q.decode([i % 65536 for i in win])}}
json.dump(res, open(out, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "read"}, indent=1)[:4000])
