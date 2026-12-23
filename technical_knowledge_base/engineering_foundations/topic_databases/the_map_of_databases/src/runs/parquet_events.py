# 12 million events = ten minutes at 20,000 a second; same four columns and widths as lesson 8's event (id UUID in order of time, user, kind, time)
# Run on 2026-12-23, DuckDB 2.0.1: 182,111,532 bytes, 15.2 for each event (id 10.5, user 2.7, time 1.4, kind 0.6).   usage: python -B parquet_events.py <empty folder outside the repository>
import duckdb,time,os,sys
f=sys.argv[1]+'/e.parquet'; c=duckdb.connect(); c.execute("SET threads=4; SELECT setseed(0.18)")
c.execute("""CREATE TABLE e AS SELECT uuidv7() id, (1+floor(random()*100000))::INT user_id, (floor(random()*20))::INT kind, TIMESTAMP '2026-06-01 12:00' + to_microseconds(i*50) used_at FROM range(12000000) t(i)""")
print(c.execute('select id from e limit 3').fetchall())
t=time.time(); c.execute(f"COPY (FROM e) TO '{f}' (FORMAT parquet, COMPRESSION zstd)"); d=time.time()-t; n=os.path.getsize(f); print('sec',d,'bytes',n,n/12e6)
print(c.execute(f"select path_in_schema,sum(total_compressed_size)/12e6 from parquet_metadata('{f}') group by 1").fetchall())
print(c.execute(f"select used_at::date,kind,count(*) from '{f}' group by all limit 2").fetchall())
