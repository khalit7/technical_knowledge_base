import duckdb

con = duckdb.connect()
con.execute("SET threads = 1")
con.execute("SET enable_external_file_cache = false")  # no cache
con.execute("CALL enable_logging('FileSystem')")
con.execute("""
    SELECT count(*), sum(tokens) FROM 'messages.parquet'
    WHERE sent_at >= '2025-09-01' AND sent_at < '2025-09-02'
""")
print(con.fetchall())
print(con.sql("""
    SELECT pos, bytes FROM duckdb_logs_parsed('FileSystem')
    WHERE op = 'READ'
"""))
