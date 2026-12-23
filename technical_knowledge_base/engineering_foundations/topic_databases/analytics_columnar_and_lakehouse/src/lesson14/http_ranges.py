"""What DuckDB asks for when messages.parquet lies on a web server. Adds "http" to l14.json.   ~/kb_data/db/env/bin/python src/lesson14/http_ranges.py
A small server on 127.0.0.1 answers range requests and writes down each one. DuckDB's official, signed httpfs extension is downloaded into ~/kb_data/db/lesson14/ext (not into ~/.duckdb);
that folder and the server are gone at the end. Unsigned extensions stay forbidden (DuckDB's default)."""
import http.server, json, os, re, shutil, threading
import duckdb, pyarrow.parquet as pq
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.expanduser('~/kb_data/db/lesson14'); F = os.path.expanduser('~/kb_data/db/world/parquet/messages.parquet'); SIZE = os.path.getsize(F); LOG = []; os.makedirs(W, exist_ok=True)


class Ranges(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def do_HEAD(self): self.send_response(200); self.send_header('Content-Length', str(SIZE)); self.send_header('Accept-Ranges', 'bytes'); self.end_headers()
    def do_GET(self):
        a, b = re.match(r'bytes=(\d*)-(\d*)', self.headers['Range']).groups(); a, b = (SIZE - int(b), SIZE - 1) if a == '' else (int(a), min(int(b or SIZE), SIZE - 1))
        LOG.append((a, b - a + 1)); f = open(F, 'rb'); f.seek(a); d = f.read(b - a + 1); f.close()
        self.send_response(206); self.send_header('Content-Range', f'bytes {a}-{b}/{SIZE}'); self.send_header('Content-Length', str(len(d))); self.end_headers(); self.wfile.write(d)


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Ranges); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{srv.server_port}/messages.parquet'
m = pq.ParquetFile(F).metadata; c = lambda g, j: m.row_group(g).column(j)
joined = {(c(g, 3).dictionary_page_offset, c(g, 5).dictionary_page_offset + c(g, 5).total_compressed_size - c(g, 3).dictionary_page_offset) for g in range(82)}   # sender to tokens, with body between
PUZZLE = f"SELECT sender, count(*), sum(tokens) FROM '{url}' GROUP BY sender ORDER BY sender"; DAY = f"SELECT count(*), sum(tokens) FROM '{url}' WHERE sent_at >= '2025-09-01' AND sent_at < '2025-09-02'"


def run(sql, threads, gap=None):
    LOG.clear(); d = duckdb.connect(config={'extension_directory': W + '/ext'})
    assert d.execute("SELECT current_setting('allow_unsigned_extensions')").fetchone()[0] in (False, 'false')
    d.execute('INSTALL httpfs'); d.execute('LOAD httpfs'); d.execute(f'SET threads = {threads}'); d.execute('SET enable_external_file_cache = false')
    if gap is not None: d.execute(f'SET parquet_prefetch_column_gap = {gap}')
    rows = d.execute(sql).fetchall(); V['httpfs'] = d.execute("SELECT extension_version, installed_from FROM duckdb_extensions() WHERE extension_name = 'httpfs'").fetchone()
    return rows, {'requests': len(LOG), 'bytes': sum(b for _, b in LOG), 'joined pieces': sum(x in joined for x in LOG)}


V = {'duckdb': duckdb.__version__, 'settings': 'enable_external_file_cache = false; parquet_prefetch_column_gap as named (default NULL: DuckDB decides)'}
try:
    R = {'versions': V, 'day': [], 'puzzle': {}}
    for _ in range(3): rows, r = run(DAY, 1); assert rows == [(27221, 4893447)]; R['day'].append(r)
    for name, th, gap, n in (('1 thread', 1, None, 10), ('4 threads', 4, None, 5), ('1 thread, gap 0', 1, 0, 3)):
        R['puzzle'][name] = []
        for _ in range(n): rows, r = run(PUZZLE, th, gap); assert rows[0][2] == 1582278701; R['puzzle'][name].append(r)
finally: srv.shutdown(); srv.server_close(); shutil.rmtree(W)
D = json.load(open(H + '/l14.json')); D['http'] = R; json.dump(D, open(H + '/l14.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(R, indent=0))
