"""Every number of lesson 8: RocksDB 11.14 (lsm.cpp) and PostgreSQL 18.7 on the same generated events. About 25 minutes.
  ~/kb_data/db/env/bin/python -B measure.py [part ...]     parts: puzzle moments bill copies larger quarter check short unsynced levels tiered filter queue stall memtables kill places (default: all); writes l8.json beside this file
Event: id (16 random bytes, a version 4 UUID), user_id (4), tokens (4), used_at (8): 32 bytes. The same file feeds both engines, 1,000 events per transaction or batch.
Memory: 32 MB for each engine (PostgreSQL: shared_buffers; RocksDB: two memtables of 2 MB and 28 MB for blocks), so that a small run has more data than memory.
Counts are the engines' own counters. RocksDB compacts in the background, so its totals can move with the timing (one flush of the log per batch, as here, gave the same total five times).
Everything lives in ~/kb_data/db/lessons/l8 and is deleted at the end; the server is this lesson's own (port 55408)."""
import json, os, shutil, statistics, subprocess, sys, time
import numpy as np
from psycopg import ClientCursor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../../src/world')
from dbw import World, BASE
OUT = HERE + '/l8.json'; out = json.load(open(OUT)) if os.path.exists(OUT) else {}
parts = sys.argv[1:] or ['puzzle', 'moments', 'bill', 'copies', 'larger', 'check', 'short', 'unsynced', 'levels', 'tiered', 'filter', 'queue', 'stall', 'memtables', 'kill', 'places']
F = BASE + '/lessons/l8'; os.makedirs(F, exist_ok=True); RND, ORD = F + '/random.bin', F + '/ordered.bin'
KIND = np.dtype([('id', 'V16'), ('user', '>i4'), ('tokens', '>i4'), ('time', '>i8')]); M = 1_000_000; EVENT = 32


def make_events(n=5_600_000):
    r = np.random.default_rng(8); a = np.zeros(n, KIND); b = r.integers(0, 256, (n, 16), dtype=np.uint8); b[:, 6] = b[:, 6] & 15 | 64; b[:, 8] = b[:, 8] & 63 | 128      # version 4
    a['id'] = b.view('V16')[:, 0]; a['user'] = 1 + (100_000 * r.random(n) ** 3).astype(int); a['tokens'] = 1 + r.geometric(1 / 180, n); a['time'] = 1_772_442_000_000_000 + np.cumsum(r.integers(1, 400_000, n)); a.tofile(RND)
    s = b[:2 * M + 5000]; order = np.lexsort(s.T[::-1]); a = a[:len(s)]; a['id'] = s[order].copy().view('V16')[:, 0]; a.tofile(ORD)              # the same ids, now arriving in order (what a version 7 id does)


class Rocks:
    def __init__(self, name='rocks', **k):
        self.d = f'{F}/{name}'; shutil.rmtree(self.d, ignore_errors=True); self.p = subprocess.Popen([F + '/lsm'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        out['rocksdb'] = self('open ' + self.d + ''.join(f' {a}={b}' for a, b in k.items()))['version']
    def __call__(self, c):
        self.p.stdin.write(c + '\n'); self.p.stdin.flush(); r = json.loads(self.p.stdout.readline())
        if isinstance(r, dict) and 'error' in r: raise RuntimeError(c + ': ' + r['error'])
        return r
    def __enter__(self): return self
    def __exit__(self, *a): self('close'); self.p.stdin.close(); self.p.wait(); shutil.rmtree(self.d, ignore_errors=True)


def bill(a, b, events):
    """What was written between two states of RocksDB, and per byte of the events."""
    d = {k: b[k] - a[k] for k in ('log', 'flushed', 'compacted')}; t = sum(d.values()); return dict(d, together=t, events=events * EVENT, times=round(t / events / EVENT, 2), parts={k: round(v / events / EVENT, 2) for k, v in d.items()})


# ---- PostgreSQL
class Events:
    """The table usage_events in PostgreSQL, fed from a file."""
    def __init__(self, path, memory='32MB'):
        self.a = np.memmap(path, KIND, 'r'); self.w = World('blank', 55408, F + '/pg', more={'shared_buffers': memory}); w = self.w
        w.run('CREATE EXTENSION pg_buffercache; CREATE EXTENSION pgstattuple; CREATE EXTENSION pageinspect; CREATE TABLE usage_events (id UUID PRIMARY KEY, user_id INTEGER, tokens INTEGER, used_at TIMESTAMPTZ)')
        self.c = w.conn.cursor(); self.k = ClientCursor(w.conn)
    def rows(self, a, n):
        e = self.a[a:a + n]; return [[x.tobytes().hex() for x in e['id']], e['user'].astype(int).tolist(), e['tokens'].astype(int).tolist(), [t / 1e6 for t in e['time'].astype(int).tolist()]]
    SQL = 'INSERT INTO usage_events SELECT i, u, t, to_timestamp(s) FROM unnest(%s::uuid[], %s::int[], %s::int[], %s::float8[]) x(i, u, t, s)'
    def load(self, a, n):
        for b in range(a, a + n, 1000): self.c.execute(self.SQL, self.rows(b, min(1000, a + n - b)))
    def one_batch(self, a):
        """1,000 events after a checkpoint: pages changed, by part."""
        w = self.w; w.run('CHECKPOINT'); self.k.execute('EXPLAIN (ANALYZE, BUFFERS, WAL, TIMING OFF, SUMMARY OFF, FORMAT JSON) ' + self.SQL, self.rows(a, 1000)); p = self.k.fetchone()[0][0]['Plan']
        by = dict(w.rows("SELECT c.relname, COUNT(*) FROM pg_buffercache b JOIN pg_class c ON b.relfilenode = pg_relation_filenode(c.oid) WHERE b.isdirty AND c.relname LIKE 'usage_events%' GROUP BY 1"))
        return {'pages changed': p['Shared Dirtied Blocks'], 'pages asked from the operating system': p['Shared Read Blocks'], 'index': by.get('usage_events_pkey', 0), 'table and its maps': by.get('usage_events', 0), 'log': p['WAL Bytes'], 'page copies in the log': p['WAL FPI']}
    def tree(self): s = self.w.rows("SELECT leaf_pages, avg_leaf_density FROM pgstatindex('usage_events_pkey')")[0]; return {'leaves': s[0], 'full, percent': s[1], 'levels': self.w.btree('usage_events_pkey')['levels'], 'index bytes': self.w.size('usage_events_pkey')['bytes'], 'table bytes': self.w.size('usage_events')['bytes']}
    def counters(self):
        w = self.w; w.rows('SELECT pg_stat_force_next_flush()'); time.sleep(1.2); w.rows('SELECT pg_stat_clear_snapshot()')
        io = {o: list(r) for o, *r in w.rows("SELECT object, SUM(write_bytes)::bigint, SUM(extend_bytes)::bigint, SUM(read_bytes)::bigint FROM pg_stat_io WHERE object = 'relation' GROUP BY 1")}['relation']; g = w.rows('SELECT wal_bytes::bigint, wal_fpi FROM pg_stat_wal')[0]; c = w.rows('SELECT num_timed + num_requested FROM pg_stat_checkpointer')[0]
        return {'pages written': io[0], 'files made longer': io[1], 'read': io[2], 'log': g[0], 'page copies': g[1], 'checkpoints': c[0]}
    def bill(self, a, n, checkpoints=1):
        """What is written for n events, with a checkpoint after each n / checkpoints of them (the last one at the end)."""
        w = self.w; w.run('CHECKPOINT'); x = self.counters(); t = time.time(); k = n // checkpoints
        for i in range(checkpoints):
            if i: w.run('CHECKPOINT')
            self.load(a + i * k, k)
        s = time.time() - t; w.run('CHECKPOINT'); y = self.counters(); d = {k: y[k] - x[k] for k in y}; together = d['pages written'] + d['log']
        return dict(d, together=together, events=n * EVENT, times=round(together / n / EVENT, 2), parts={k: round(d[k] / n / EVENT, 2) for k in ('pages written', 'log')}, seconds=round(s, 1))
    def end(self): self.w.remove()


def reads_pg(e, n_old, few=100):
    """1,000 lookups of present and of absent ids, and 1,000 ranges of 100 events from a random id on: pages visited (hit + read) for each."""
    w = e.w; w.run('VACUUM ANALYZE usage_events'); R = {}
    def pages(sql, ids):
        e.k.execute('EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) ' + sql, [ids]); e.k.execute('EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) ' + sql, [ids]); p = e.k.fetchone()[0][0]['Plan']; return {'pages': (p['Shared Hit Blocks'] + p['Shared Read Blocks']) / len(ids), 'rows': p['Actual Rows'] * p['Actual Loops']}
    there = [x.tobytes().hex() for x in e.a['id'][:n_old:n_old // 1000]][:1000]; absent = [x.tobytes().hex() for x in np.memmap(RND, KIND, 'r')['id'][5_100_000:5_101_000]]; w.run('SET enable_hashjoin = off; SET enable_mergejoin = off; SET enable_seqscan = off; SET enable_bitmapscan = off')
    J = 'SELECT {} FROM unnest(%s::uuid[]) k CROSS JOIN LATERAL (SELECT * FROM usage_events WHERE id {} k {}) x'
    R['one event, present'] = pages(J.format('x.*', '=', ''), there); R['one event, absent'] = pages(J.format('x.*', '=', ''), absent); R['100 in id order, whole rows'] = pages(J.format('x.*', '>=', 'ORDER BY id LIMIT 100'), there); R[f'{few} in id order, ids only'] = pages('SELECT x.id FROM unnest(%s::uuid[]) k CROSS JOIN LATERAL (SELECT id FROM usage_events WHERE id >= k ORDER BY id LIMIT ' + str(few) + ') x', there); return R


def reads_rocks(r, n_old, path=RND):
    f = lambda x, n: {'blocks': x['blocks'] / n, 'files whose filter was asked': (x['filter_no'] + x['filter_maybe']) / n, 'filter said maybe, wrongly': x['filter_maybe'] - x['filter_right'], 'filters asked in vain': x['filter_no'] + x['filter_maybe'] - x['filter_right'], 'found': x['found']}
    s = n_old // 20000; return {'one event, present': f(r(f'get {path} 0 20000 {s}'), 20000), 'one event, absent': f(r(f'get {RND} 5100000 20000 5'), 20000), '100 in id order, whole rows': {'blocks': r(f'scan {path} 1000 {n_old // 1000} 100')['blocks'] / 1000}}


shutil.rmtree(F + '/build', ignore_errors=True); E = BASE + '/env'
subprocess.run(['g++', '-O2', '-std=c++20', '-I', E + '/include', HERE + '/lsm.cpp', '-L', E + '/lib', '-Wl,-rpath,' + E + '/lib', '-lrocksdb', '-o', F + '/lsm'], check=True)
if not (os.path.exists(RND) and os.path.exists(ORD)): make_events()
START, NEXT = 1_005_000, M                                                   # 1 million old events, five batches of 1,000, then the million of the bill


def one_store(e, path):
    """PostgreSQL: a million old events, five batches, the bill for the next million, the reads."""
    e.load(0, M); R = {'tree at 1 million': e.tree(), 'batches': [e.one_batch(M + 1000 * i) for i in range(5)]}; R['bill'] = e.bill(START, NEXT); R['tree at 2 million'] = e.tree(); return R


if 'puzzle' in parts:
    P = {}; e = Events(RND); P['PostgreSQL, random ids'] = one_store(e, RND); P['PostgreSQL, random ids']['reads'] = reads_pg(e, 2 * M); e.end()
    e = Events(ORD); P['PostgreSQL, ids in order'] = one_store(e, ORD); e.end()
    with Rocks() as r:
        r(f'load {RND} 0 {M} 1000 1'); a = r('wait'); P['RocksDB'] = Q = {'before': a, 'files before': len(r('files')), 'batches': []}
        for i in range(5):
            x, f = r('stats'), r('files'); y = r(f'load {RND} {M + 1000 * i} 1000 1000 1'); g = r('files')
            Q['batches'].append({'log': y['log'] - x['log'], 'in memory before': x['in_memtable'], 'in memory after': y['in_memtable'], 'blocks read': y['blocks_from_file'] - x['blocks_from_file'], 'read by compaction': y['compaction_read'] - x['compaction_read'], 'flushed': y['flushed'] - x['flushed'], 'old files the same': f == g})
        a = r('flush'); a = r('wait'); t = time.time(); r(f'load {RND} {START} {NEXT} 1000 1'); s = time.time() - t; r('flush'); b = r('wait'); Q['bill'] = dict(bill(a, b, NEXT), seconds=round(s, 1), read_by_compaction=b['compaction_read'] - a['compaction_read']); Q['after'] = b
        Q['file bytes per level'] = [sum(f['bytes'] for f in r('files') if f['level'] == l) for l in range(7)]; Q['reads'] = reads_rocks(r, 2 * M)
    out['puzzle'] = P
if 'moments' in parts:                                                       # the same 1,000 events at 60 different moments: is an old file read or changed?
    X = []
    with Rocks() as r:
        r(f'load {RND} 0 {M} 1000 1'); r('wait')
        for i in range(60):
            at = M + i * 9000; x, f = r('stats'), {q['name'] for q in r('files')}; r(f'load {RND} {at} 1000 1000 1'); y = r('wait'); g = {q['name'] for q in r('files')}
            X.append({'in memory before': x['in_memtable'], 'flush': y['flushed'] > x['flushed'], 'compaction': y['compacted'] > x['compacted'], 'old files gone': len(f - g), 'new files': len(g - f), 'log': y['log'] - x['log']}); r(f'load {RND} {at + 1000} 8000 1000 1'); r('wait')
    out['moments'] = {'events in a full memtable': max(q['in memory before'] for q in X), 'moments': len(X), 'nothing but log and memory': sum(not q['flush'] for q in X), 'with a flush': sum(q['flush'] for q in X), 'with a flush and a compaction': sum(q['compaction'] for q in X), 'all': X}
if 'bill' in parts:                                                          # repeats of the bill
    B = {'RocksDB, five times': [], 'PostgreSQL, random ids, twice more': []}
    for i in range(2): e = Events(RND); e.load(0, START); B['PostgreSQL, random ids, twice more'].append(e.bill(START, NEXT)); e.end()
    for i in range(5):
        with Rocks() as r: r(f'load {RND} 0 {START} 1000 1'); r('flush'); a = r('wait'); r(f'load {RND} {START} {NEXT} 1000 1'); r('flush'); b = r('wait'); B['RocksDB, five times'].append(bill(a, b, NEXT))
    with Rocks() as r: r(f'load {ORD} 0 {START} 1000 1'); r('flush'); a = r('wait'); r(f'load {ORD} {START} {NEXT} 1000 1'); r('flush'); b = r('wait'); B['RocksDB, ids in order'] = dict(bill(a, b, NEXT), file_bytes=b['file_bytes'], files=b['files_per_level'])
    out['bill again'] = B
if 'larger' in parts:                                                        # 128 MB for each engine, PostgreSQL's default: now the whole index fits into it; one checkpoint, or one after every 100,000 events. RocksDB: only the memtables (8 MB) and the memory for blocks (112 MB) grow
    G = {}
    for name, path in (('random ids', RND), ('ids in order', ORD)):
        for k in (1, 10): e = Events(path, '128MB'); e.load(0, START); G[f'PostgreSQL, {name}, checkpoints {k}'] = dict(e.bill(START, NEXT, k), tree=e.tree()); e.end()
    with Rocks(memtable=8_000_000, cache=112_000_000) as r: r(f'load {RND} 0 {START} 1000 1'); r('flush'); a = r('wait'); r(f'load {RND} {START} {NEXT} 1000 1'); r('flush'); b = r('wait'); G['RocksDB'] = dict(bill(a, b, NEXT), files=b['files_per_level'])
    out['128 MB each'] = G
if 'quarter' in parts or len(sys.argv) == 1:                                 # the same 128 MB, random ids, a checkpoint after every 250,000 events
    e = Events(RND, '128MB'); e.load(0, START); out['a checkpoint every 250,000 events'] = e.bill(START, NEXT, 4); e.end()
if 'copies' in parts:                                                        # the bytes of page copies in the log of the 32 MB bill, read from the log itself
    e = Events(RND); e.load(0, START); w = e.w; w.run('CREATE EXTENSION pg_walinspect; CHECKPOINT'); a = w.rows('SELECT pg_current_wal_lsn()::text')[0][0]; e.load(START, NEXT)
    r = w.rows("SELECT SUM(count)::bigint, SUM(record_size)::bigint, SUM(fpi_size)::bigint FROM pg_get_wal_stats(%s, pg_current_wal_flush_lsn())", (a,))[0]; out['page copies'] = {'records': r[0], 'bytes of records': r[1], 'bytes of page copies': r[2], 'share, %': round(100 * r[2] / (r[1] + r[2]), 1)}; e.end()
# (blocks_looked_into and blocks_from_file also count the blocks that merges read: take away the 63,464 of the same million without a look, 'puzzle' after minus before)
if 'check' in parts:                                                         # RocksDB asks for each id before it stores it (what PostgreSQL's primary key does); then the same 1,000 events are sent again
    with Rocks() as r:
        r(f'load {RND} 0 {START} 1000 1'); r('flush'); a = r('wait'); t = time.time(); r(f'load {RND} {START} {NEXT} 1000 1 1'); s = time.time() - t; r('flush'); b = r('wait')
        C = dict(bill(a, b, NEXT), seconds=round(s, 1), blocks_looked_into=b['data_blocks'] - a['data_blocks'], blocks_from_file=b['blocks_from_file'] - a['blocks_from_file']); y = r(f'load {RND} {START} 1000 1000 1 1'); C['stored of 1,000 sent again'] = y['in_memtable']; out['check'] = C
if 'short' in parts:                                                         # ranges of 10 neighbouring ids, 2 million events; and in RocksDB with 17 files piled up in level 0
    S = {}; e = Events(RND); e.load(0, 2 * M + 5000); S['PostgreSQL, ids only'] = reads_pg(e, 2 * M, 10)['10 in id order, ids only']; e.end()
    with Rocks() as r: r(f'load {RND} 0 {2 * M + 5000} 1000 1'); r('flush'); b = r('wait'); S['RocksDB'] = {'files': b['files_per_level'], 'blocks': r(f'scan {RND} 1000 2000 10')['blocks'] / 1000}
    with Rocks(off=1) as r:                                                 # no compaction by itself
        r(f'load {RND} 0 {2 * M + 5000 - 520_000} 1000 1'); r('flush'); r('compact'); r(f'load {RND} {2 * M + 5000 - 520_000} 520000 1000 1'); r('flush'); b = r('stats'); S['RocksDB, files piled up'] = {'files': b['files_per_level'], 'blocks': r(f'scan {RND} 1000 2000 10')['blocks'] / 1000}
    out['short ranges'] = S
if 'unsynced' in parts:                                                      # the bill without waiting for the disk, six times: it moves with the timing
    U = []
    for i in range(6):
        with Rocks() as r: r(f'load {RND} 0 {START} 1000 0'); r('flush'); a = r('wait'); r(f'load {RND} {START} {NEXT} 1000 0'); r('flush'); b = r('wait'); U.append(bill(a, b, NEXT)['times'])
    out['bill without waiting for the disk'] = U
if 'levels' in parts:                                                        # on to 5 million events
    with Rocks() as r: r(f'load {RND} 0 {5 * M} 1000 1'); r('flush'); b = r('wait'); out['5 million'] = {'after': b, 'bytes per level': [sum(f['bytes'] for f in r('files') if f['level'] == l) for l in range(7)], 'largest file': max(f['bytes'] for f in r('files')), 'bill from the first event': bill(dict.fromkeys(('log', 'flushed', 'compacted'), 0), b, 5 * M), 'reads': reads_rocks(r, 5 * M)}
if 'tiered' in parts:                                                        # 2 million events, then 2 million corrections of random old events
    T = {}; a = np.memmap(RND, KIND, 'r')[:2 * M].copy(); a = a[np.random.default_rng(9).integers(0, 2 * M, 2 * M)]; a['tokens'] = a['tokens'] + 1; a.tofile(F + '/again.bin')
    for name, k in (('leveled', {}), ('tiered, 4 runs', {'tiered': 1}), ('tiered, 10 runs', {'tiered': 1, 'trigger': 10})):
        T[name] = []
        for i in range(3):
            with Rocks(**k) as r:
                r(f'load {RND} 0 {2 * M} 1000 1'); r('flush'); s = r('wait'); r('watch'); peak, size = [], []
                for j in range(20): r(f'load {F}/again.bin {j * 100_000} 100000 1000 1'); q = r('wait'); peak.append(q['files_per_level'][0] + sum(x > 0 for x in q['files_per_level'][1:])); size.append(q['file_bytes'])
                r('flush'); q = r('wait'); seen = r('seen'); g = reads_rocks(r, 2 * M); fin = r('compact'); T[name].append(dict(bill(s, q, 2 * M), files=q['files_per_level'], runs_median=statistics.median(peak), runs_most=max(peak), space_median=round(statistics.median(size) / fin['file_bytes'], 2), space_most=round(max(size) / fin['file_bytes'], 2), space_at_the_end=round(q['file_bytes'] / fin['file_bytes'], 2), smallest=fin['file_bytes'], reads=g, runs_most_while_merging=seen['pieces'], space_most_while_merging=round(seen['bytes'] / fin['file_bytes'], 2)))
    out['tiered'] = T; os.remove(F + '/again.bin')
if 'filter' in parts:                                                        # 5 million events, 20,000 absent ids: with and without a filter. Compaction is waited for after every 25,000 events, so that the files are the same in every run
    X = {}
    for bits in (0, 5, 10, 16):
        with Rocks(filter=bits) as r:
            [(r(f'load {RND} {j} 25000 1000 1'), r('wait')) for j in range(0, 5 * M - 100_000, 25_000)]; r(f'load {RND} {5 * M - 100_000} 100000 1000 1'); r('flush'); b = r('pause'); q = reads_rocks(r, 5 * M); r('resume'); X[f'{bits} bits per key'] = dict(q, files=b['files_per_level'], memory=b['index_and_filter_memory'], file_bytes=b['file_bytes'])
    out['filter'] = X
if 'queue' in parts:                                                         # jobs in order; the first n are done and deleted; then ask for the oldest that waits
    X = []
    for n in (1_000, 10_000, 100_000):
        with Rocks(memtable=64_000_000) as r:
            r(f'qput 0 {n + 10}'); r('flush'); a = r('qfirst'); r(f'qdel 0 {n}'); b = r('qfirst'); r('flush'); c = r('qfirst'); f = r('files'); r('compact'); X.append({'done': n, 'before the deletes': a, 'after': b, 'after the flush': c, 'files': f, 'after the compaction': r('qfirst'), 'files then': r('files')})
    out['queue'] = X
if 'stall' in parts:                                                         # compaction may write only 25 MB a second, flushes included (a slow or busy disk), and the loads do not wait for the disk, so that events come as fast as they can: files pile up in level 0
    X, W, name = {}, {}, lambda b: 'no limit' if not b else f'{b / 1e6:.0f} MB/s'
    for limit in (0, 25_000_000):
        rows = []
        with Rocks(limit=limit) as r:
            for i in range(30):
                t = time.time(); q = r(f'load {RND} {i * 100_000} 100000 1000 0'); s = time.time() - t; g = r(f'get {RND} 5100000 2000 5'); rows.append({'events': (i + 1) * 100_000, 'seconds': round(s, 2), 'files in level 0': q['files_per_level'][0], 'waiting for compaction': q['pending_compaction'], 'stalled so far, s': round(q['stall_micros'] / 1e6, 2), 'files asked for an absent id': (g['filter_no'] + g['filter_maybe']) / 2000})
            W[name(limit)] = r('why')
        X['no limit' if not limit else f'{limit / 1e6:.0f} MB/s'] = rows
    out['stall'] = X; out['why the writes waited'] = W
if 'memtables' in parts:                                                     # the slow disk of 'stall' again, 3 million events, with larger memtables, and with tiered compaction; twice each
    X = {}
    for name, k in (('2 MB', {}), ('8 MB', dict(memtable=8_000_000)), ('32 MB', dict(memtable=32_000_000)), ('2 MB, tiered', dict(tiered=1, trigger=10))):
        X[name] = []
        for i in range(2):
            with Rocks(limit=25_000_000, **k) as r:
                t = time.time(); q = r(f'load {RND} 0 {3 * M} 1000 0'); s = time.time() - t
                X[name].append({'seconds': round(s, 2), 'waited, s': round(q['stall_micros'] / 1e6, 2), 'files': q['files_per_level'], 'written for each event so far': {a: round(q[a] / 3 / M, 1) for a in ('log', 'flushed', 'compacted')}, 'waiting for compaction': q['pending_compaction'], 'why': r('why')})
    out['slow disk, by memtable'] = X
if 'kill' in parts:                                                          # 20,000 events answered, then SIGKILL, then a new start
    with Rocks(memtable=64_000_000) as r:
        r(f'load {RND} 0 20000 1000 1'); a = r('stats'); d = r.d; r.p.kill(); r.p.wait(); r.p = subprocess.Popen([F + '/lsm'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        r(f'open {d} memtable=64000000'); out['kill'] = {'in the memtable': a['in_memtable'], 'flushed before the kill': a['flushed'], 'found after the restart': r(f'get {RND} 0 20000 1')['found']}
if 'places' in parts:                                                        # where the 1,000 ids of the puzzle's first batch belong between the smallest possible id and the largest (for the figure)
    out['places'] = sorted(round(int.from_bytes(x.tobytes()[:4], 'big') / 2 ** 32, 4) for x in np.memmap(RND, KIND, 'r')['id'][M:M + 1000])
if len(sys.argv) == 1: shutil.rmtree(F)
json.dump(out, open(OUT, 'w'), indent=1); print('written', OUT)
