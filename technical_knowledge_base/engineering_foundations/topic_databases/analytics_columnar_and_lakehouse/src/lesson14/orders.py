"""Why the file sorted by sender is smaller and the shuffled one larger, and what the first one costs a question about one day.
Adds "orders" to l14.json; run after measure.py. Its own files go to ~/kb_data/db/lesson14 and are deleted.   ~/kb_data/db/env/bin/python src/lesson14/orders.py"""
import json, os, shutil
import duckdb
J = os.path.dirname(os.path.abspath(__file__)) + '/l14.json'; D = json.load(open(J)); F = os.path.expanduser('~/kb_data/db/world/parquet/messages.parquet')
W = os.path.expanduser('~/kb_data/db/lesson14'); os.makedirs(W); R = {}
DAY = "sent_at >= '2025-09-01' AND sent_at < '2025-09-02'"
def read(f, w):
    c = duckdb.connect()
    for s in ("SET threads = 1", "SET enable_external_file_cache = false", "CALL enable_logging('FileSystem')"): c.execute(s)
    a = c.execute(f"SELECT count(*), sum(tokens) FROM '{f}' WHERE {w}").fetchone()
    return [int(x) for x in a], int(c.execute("SELECT sum(bytes) FROM duckdb_logs_parsed('FileSystem') WHERE op = 'READ'").fetchone()[0])
try:
    for name, order in (('by time', None), ('by sender', 'sender, id'), ('shuffled', 'hash(id), id')):
        f = F if not order else W + '/x.parquet'
        if order: duckdb.sql(f"COPY (FROM '{F}' ORDER BY {order}) TO '{f}' (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 122880)")
        m = duckdb.sql(f"SELECT path_in_schema, sum(total_compressed_size), coalesce(sum(bloom_filter_length), 0), count(dictionary_page_offset) FROM parquet_metadata('{f}') GROUP BY ALL").fetchall()
        R[name] = {'file': os.path.getsize(f), 'columns': {a: int(b) for a, b, _, _ in m}, 'lookup tables': sum(int(x[2]) for x in m), 'body: row groups with a dictionary': [x[3] for x in m if x[0] == 'body'][0], 'one day': read(f, DAY), 'users': read(f, "sender = 'user'")}
        assert R[name]['one day'][0] == [27221, 4893447] and R[name]['users'][0] == R['by time']['users'][0]
    R['different texts'] = dict(duckdb.sql(f"SELECT sender, count(DISTINCT body) FROM '{F}' GROUP BY ALL").fetchall())
finally: shutil.rmtree(W)
D['orders'] = R; json.dump(D, open(J, 'w'), indent=1, ensure_ascii=False); print(json.dumps(R, indent=1))
