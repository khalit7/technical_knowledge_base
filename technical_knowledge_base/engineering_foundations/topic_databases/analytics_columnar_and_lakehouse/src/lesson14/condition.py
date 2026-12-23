"""One day asked in three ways: rows, tokens, and the bytes DuckDB reads (one thread). Adds the result to l14.json as "condition".   ~/kb_data/db/env/bin/python lesson14/condition.py"""
import json, os
import duckdb
J = os.path.dirname(os.path.abspath(__file__)) + '/l14.json'; D = json.load(open(J)); D['condition'] = {}; F = os.path.expanduser('~/kb_data/db/world/parquet/messages.parquet')
for w in ("sent_at >= '2025-09-01' AND sent_at < '2025-09-02'", "sent_at::date = '2025-09-01'", "strftime(sent_at, '%Y-%m-%d') = '2025-09-01'"):
    c = duckdb.connect()
    for s in ("SET threads = 1", "SET enable_external_file_cache = false", "CALL enable_logging('FileSystem')"): c.execute(s)
    row = c.execute(f"SELECT count(*), sum(tokens) FROM '{F}' WHERE {w}").fetchone(); assert row == (27221, 4893447)
    D['condition'][w] = int(c.execute("SELECT sum(bytes) FROM duckdb_logs_parsed('FileSystem') WHERE op = 'READ'").fetchone()[0])
print(D['condition']); assert list(D['condition'].values())[2] > D['columns']['sent_at']['compressed'] + 262144; json.dump(D, open(J, 'w'), indent=1, ensure_ascii=False)
