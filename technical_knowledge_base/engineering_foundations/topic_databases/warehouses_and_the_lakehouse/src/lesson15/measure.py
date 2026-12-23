"""All runs of lesson 15 (Iceberg through pyiceberg 0.12.0, Delta through deltalake 1.7.0, DuckDB 2.0.1, pyarrow 27.0.0). Writes l15.json beside this file.
usage: python -B measure.py WORLD_PARQUET WORK_FOLDER [part ...]     (parts: folder puzzle table expire writers prune small delta partition columns users footer lost top chunks; needs about 1 GB in WORK_FOLDER)
The files of the world are only read. Bytes, files, rows and versions repeat (pyiceberg's file names are random, so its own files may differ by some bytes)."""
import json, os, shutil, sqlite3, subprocess, sys, time
from pathlib import Path
import duckdb, pyarrow as pa, pyarrow.compute, pyarrow.parquet as pq
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.expressions import In
import pyiceberg.table as PT
H = Path(__file__).resolve().parent; WORLD, WORK = Path(sys.argv[1]), Path(sys.argv[2]).absolute(); parts = sys.argv[3:] or 'folder puzzle table expire writers prune small delta partition columns users footer lost top chunks'.split()
OUT = H / 'l15.json'; R = json.loads(OUT.read_text()) if OUT.exists() else {}
def save(k, v): R[k] = v; OUT.write_text(json.dumps(R, indent=1, default=str)); print(k, json.dumps(v, default=str)[:1500], '\n', flush=True)
con = duckdb.connect(); con.execute('SET threads=4'); con.execute("SET TimeZone='UTC'")
sql = lambda q: con.sql(q).fetchall()
MSG, CH = WORLD / 'messages.parquet', WORLD / 'chats.parquet'
lucia = [r[0] for r in sql(f"SELECT id FROM '{CH}' WHERE user_id = 3 ORDER BY id")]; HERS = f"chat_id IN ({','.join(map(str, lucia))})"
size = lambda fs: sum(os.path.getsize(str(f).replace('file://', '')) for f in fs)
def fresh(n): p = WORK / n; shutil.rmtree(p, ignore_errors=True); p.mkdir(parents=True); return p
def days(): return sorted((WORK / 'nights').glob('*.parquet'))
def copy_nights(n):
    p = fresh(n)
    for f in days(): os.link(f, p / f.name)     # hard links: a file is never changed in place below, only replaced
    return p
def catalog(p): c = SqlCatalog('local', uri=f'sqlite:///{p}/catalog.db', warehouse=f'file://{p}'); c.create_namespace_if_not_exists('chat'); return c
paths = lambda scan: [t.file.file_path.replace('file://', '') for t in scan.plan_files()]
def total(files): return list(sql(f"SELECT count(*), sum(tokens)::BIGINT, count(*) FILTER ({HERS}) FROM read_parquet({[str(f) for f in files]})")[0])
def read_bytes(q):
    """bytes DuckDB reads from files for one question, one thread, no cache (as in lesson 14)"""
    c = duckdb.connect(); c.execute('SET threads=1'); c.execute('SET enable_external_file_cache=false'); c.execute("CALL enable_logging('FileSystem')"); a = c.execute(q).fetchall()
    n, b, f = c.execute("SELECT count(*), sum(bytes)::BIGINT, count(DISTINCT path) FROM duckdb_logs_parsed('FileSystem') WHERE op='READ'").fetchone(); return {'answer': a, 'reads': n, 'bytes': b, 'files': f}
def kinds(p):
    k = {'data': [], 'metadata.json': [], 'manifest list': [], 'manifest': []}
    for f in Path(p).rglob('*'):
        if f.is_file():
            if f.suffix == '.parquet': k['data'].append(f)
            elif f.name.endswith('.metadata.json'): k['metadata.json'].append(f)
            elif f.name.startswith('snap-'): k['manifest list'].append(f)
            elif f.suffix == '.avro': k['manifest'].append(f)
    return {a: {'files': len(v), 'bytes': size(v)} for a, v in k.items()}

if 'folder' in parts:                                       # one file for each day, as the nightly export of lesson 14 writes them
    p = fresh('nights'); con.execute(f"CREATE OR REPLACE TABLE m AS FROM '{MSG}'")
    for (d,) in sql("SELECT DISTINCT sent_at::date FROM m ORDER BY 1"): con.execute(f"COPY (FROM m WHERE sent_at >= '{d}' AND sent_at < '{d}'::date + 1 ORDER BY id) TO '{p}/messages_{d}.parquet' (FORMAT parquet, COMPRESSION zstd)")
    con.execute('DROP TABLE m'); f = days(); her = sql(f"SELECT sent_at::date::varchar, count(*) FROM '{MSG}' WHERE {HERS} GROUP BY 1 ORDER BY 1")
    save('folder', {'files': len(f), 'bytes': size(f), 'smallest': min(map(os.path.getsize, f)), 'largest': max(map(os.path.getsize, f)), 'first': f[0].name, 'last': f[-1].name, 'total': total(f), 'her chats': len(lucia), 'her messages by day': her,
                    'rows of her days': [sql(f"SELECT count(*) FROM '{p}/messages_{d}.parquet'")[0][0] for d, _ in her], 'bytes of her days': [os.path.getsize(p / f'messages_{d}.parquet') for d, _ in her]})
her_days = [d for d, _ in R['folder']['her messages by day']]
def without(src, dst): con.execute(f"COPY (FROM '{src}' WHERE NOT ({HERS})) TO '{dst}' (FORMAT parquet, COMPRESSION zstd)")
if 'puzzle' in parts:
    v = {}; look = lambda p: total(sorted(p.glob('*.parquet')))
    p = copy_nights('job1'); s = [['before', look(p)]]                                             # new files first, then the old ones go
    for d in her_days: without(p / f'messages_{d}.parquet', p / f'messages_{d}_new.parquet')
    s.append(['7 new files written, 7 old ones still there', look(p)]); listed = sorted(p.glob('*.parquet'))
    for d in her_days: os.remove(p / f'messages_{d}.parquet')
    s.append(['7 old files removed', look(p)]); v['write, then remove'] = s
    try: total(listed); v['a list made before the files were removed'] = 'no error'
    except Exception as e: v['a list made before the files were removed'] = type(e).__name__ + ': ' + str(e).replace(str(WORK), '')[:200]
    p = copy_nights('job2'); new = fresh('job2new'); s = [['before', look(p)]]                       # old files go first
    for d in her_days: without(p / f'messages_{d}.parquet', new / f'messages_{d}.parquet'); os.remove(p / f'messages_{d}.parquet')
    s.append(['7 old files removed', look(p)])
    for d in her_days: os.rename(new / f'messages_{d}.parquet', p / f'messages_{d}.parquet')
    s.append(['7 new files in place', look(p)]); v['remove, then write'] = s
    p = copy_nights('job3'); s = [['before', look(p)]]                                              # the same name, each file replaced in one step
    for i, d in enumerate(her_days):
        without(p / f'messages_{d}.parquet', new / 'x.parquet'); os.replace(new / 'x.parquet', p / f'messages_{d}.parquet')
        if i == 2: s.append(['3 of 7 replaced', look(p)])
    s.append(['7 of 7 replaced', look(p)]); v['same name'] = s
    for x in ('job1', 'job2', 'job2new', 'job3'): shutil.rmtree(WORK / x)
    save('puzzle', v)
def make_table(name, props=None):
    p = copy_nights(name + '_files'); w = fresh(name); c = catalog(w); fs = sorted(p.glob('*.parquet'))
    t = c.create_table('chat.messages', schema=pq.read_schema(fs[0]), properties=props or {}); t.add_files([f'file://{f}' for f in fs]); return c, t, p, w
if 'table' in parts or 'expire' in parts or 'prune' in parts:
    c, t, p, w = make_table('big'); v = {'after add_files': kinds(w), 'versions': []}; ptr = lambda: sqlite3.connect(w / 'catalog.db').execute('SELECT metadata_location FROM iceberg_tables').fetchone()[0].split('/')[-1][:5]
    load = lambda: c.load_table('chat.messages'); s1 = t.current_snapshot().snapshot_id; v['pointer'] = [ptr()]
    if 'prune' in parts:
        q = {}; day = "sent_at >= '2025-09-01T00:00:00' AND sent_at < '2025-09-02T00:00:00'"; D1 = "sent_at >= '2025-09-01' AND sent_at < '2025-09-02'"
        opened = []; from pyiceberg.io.pyarrow import PyArrowFile
        real = PyArrowFile.open; PyArrowFile.open = lambda self, *a, **k: (opened.append(self.location), real(self, *a, **k))[1]
        t2 = load(); f = paths(t2.scan(row_filter=day)); PyArrowFile.open = real; meta = [x for x in opened]
        q['one day'] = {'files in the table': len(paths(t2.scan())), 'files to open': len(f), 'metadata files opened': len(set(meta)), 'metadata bytes': size(set(meta)), **read_bytes(f"SELECT count(*), sum(tokens)::BIGINT FROM read_parquet({f}) WHERE {D1}")}
        q['one day, no list: the footers of the folder'] = read_bytes(f"SELECT count(*), sum(tokens)::BIGINT FROM '{p}/*.parquet' WHERE {D1}")
        ch = 500025; f = paths(t2.scan(row_filter=f'chat_id == {ch}')); q['one chat'] = {'files to open': len(f), 'files that hold it': sql(f"SELECT count(DISTINCT sent_at::date) FROM '{MSG}' WHERE chat_id = {ch}")[0][0], **read_bytes(f"SELECT count(*), sum(tokens)::BIGINT FROM read_parquet({f}) WHERE chat_id = {ch}")}
        q['her chats'] = {'files to open': len(paths(t2.scan(row_filter=In('chat_id', lucia))))}
        al = [f'{x}' for x in sorted(paths(t2.scan()))]; spot = lambda g: [al.index(x) for x in sorted(g)]; q['cells'] = {'day': spot(paths(t2.scan(row_filter=day))), 'chat': spot(f), 'chat holds': [i for i, x in enumerate(al) if con.sql(f"SELECT count(*) FROM '{x}' WHERE chat_id = {ch}").fetchall()[0][0]]}
        save('prune', q)
    stops = [['before', total(paths(load().scan())), total([x for x in p.glob('*.parquet')] + [x for x in w.rglob('*.parquet')])]]; old_reader = load()
    tx = t.transaction(); tx.delete(In('chat_id', lucia)); stops.append(['new files written, pointer not moved', total(paths(load().scan())), total(list(p.glob('*.parquet')) + list(w.rglob('*.parquet')))]); v['pointer'].append(ptr())
    new = sorted(w.rglob('*.parquet')); v['new files'] = {'files': len(new), 'bytes': size(new)}
    tx.commit_transaction(); v['pointer'].append(ptr()); stops.append(['pointer moved', total(paths(load().scan())), total(list(p.glob('*.parquet')) + list(w.rglob('*.parquet')))])
    v['the reader that started before'] = total(paths(old_reader.scan())); v['stops (new reader of the table, reader of the folder)'] = stops
    a, b = set(paths(old_reader.scan())), set(paths(load().scan())); v['files reused, gone from the list, new'] = [len(a & b), len(a - b), len(b - a)]; v['after the delete'] = kinds(w)
    t = load(); v['snapshots'] = [{'id': s.snapshot_id, 'operation': str(s.summary.operation), 'files': s.summary['total-data-files'], 'rows': s.summary['total-records']} for s in t.snapshots()]
    v['as of the first version'] = total(paths(t.scan(snapshot_id=s1)))
    k0 = kinds(w)
    from pyiceberg.types import StringType
    with t.update_schema() as u: u.add_column('language', StringType())
    k1 = kinds(w); v['add a column'] = {a: k1[a]['files'] - k0[a]['files'] for a in k1}; x = load().scan(row_filter="sent_at >= '2025-09-01T00:00:00' AND sent_at < '2025-09-02T00:00:00'").to_arrow(); v['add a column']['rows of a day'] = x.num_rows; v['add a column']['language is missing in'] = x['language'].null_count
    if 'table' in parts: save('table', v)
    if 'expire' in parts:
        allf = lambda: list(p.glob('*.parquet')) + list(w.rglob('*.parquet')); hold = lambda: [f for f in allf() if total([f])[2]]
        z = load(); q = z.current_snapshot(); keep = {z.metadata_location, q.manifest_list} | {m.manifest_path for m in q.manifests(z.io)}; first = len([f for f in Path(w).rglob('*') if f.suffix in ('.json', '.avro') and f'file://{f}' not in keep])
        parts_of = {m.manifest_path: m for x in z.snapshots() for m in x.manifests(z.io)}          # the parts of all lists, and those that name one of the 7 replaced files
        naming = {k for k, m in parts_of.items() if any(Path(y.data_file.file_path.replace('file://', '')).parent == p and y.data_file.file_path.split('messages_')[-1][:10] in her_days for y in m.fetch_manifest_entry(z.io, discard_deleted=False))}
        named = lambda: len([k for k in naming if os.path.exists(k.replace('file://', ''))]); newest = lambda: (lambda x: len([m for m in x.current_snapshot().manifests(x.io) if m.manifest_path in naming]))(load())
        e = {'after the delete': {'list parts that name the replaced files': named(), 'of these on the newest list': newest(), 'files on disk': len(allf()), 'bytes': size(allf()), 'files with her messages': len(hold()), 'her messages found': total(hold())[2]}}
        t = load(); t.append(t.scan(limit=1).to_arrow().slice(0, 0)); e['after the next append (without rows)'] = {'files with her messages': len(hold()), 'list parts that name the replaced files': named(), 'of these on the newest list': newest()}
        t = load(); ids = [s.snapshot_id for s in t.snapshots() if s.snapshot_id != t.current_snapshot().snapshot_id]; t.maintenance.expire_snapshots().by_ids(ids).commit(); t = load()
        e['expired'] = {'snapshots left': len(t.snapshots()), 'files on disk': len(allf()), 'files with her messages': len(hold())}
        e['expired']['the old snapshot in the table'] = str(t.snapshot_by_id(s1))
        try: t.scan(snapshot_id=s1).to_arrow(); e['expired']['reading it'] = 'worked'
        except ValueError as x: e['expired']['reading it'] = str(x)[:18]      # (plan_files alone gives an empty list and no error, pyiceberg 0.12.0)
        used = {f for s in t.snapshots() for f in paths(t.scan(snapshot_id=s.snapshot_id))}; gone = [f for f in allf() if str(f) not in used]; e['not on any list'] = {'files': len(gone), 'bytes': size(gone)}
        def old_lists():                                    # list files that the current snapshot does not need
            z = load(); q = z.current_snapshot(); keep = {z.metadata_location, q.manifest_list} | {m.manifest_path for m in q.manifests(z.io)}; return [f for f in Path(w).rglob('*') if f.suffix in ('.json', '.avro') and f'file://{f}' not in keep]
        e['expired']['old list files'] = len(old_lists()); e['expired']['list parts that name the replaced files'] = named()
        e['smallest and largest text that the list keeps for one file'] = next([str(d.file.lower_bounds[5]), str(d.file.upper_bounds[5])] for d in t.scan().plan_files() if her_days[0] not in d.file.file_path)
        for f in gone: os.remove(f)
        e['removed'] = {'files on disk': len(allf()), 'bytes': size(allf()), 'files with her messages': len(hold()), 'old list files': len(old_lists()), 'list parts that name the replaced files': named(), 'table': total(paths(load().scan()))}; e['after the delete']['old list files'] = first
        for f in old_lists(): f.unlink()
        e['old lists removed'] = {'old list files': len(old_lists()), 'list parts that name the replaced files': named(), 'list files left': len([f for f in Path(w).rglob('*') if f.suffix in ('.json', '.avro')]), 'files with her messages': len(hold()), 'table': total(paths(load().scan()))}; save('expire', e)
    shutil.rmtree(p); shutil.rmtree(w)
if 'writers' in parts:
    v = {}; w = fresh('two'); c = catalog(w); day = pq.read_table(WORK / 'nights' / 'messages_2025-09-01.parquet'); A, B = day.slice(0, 300), day.slice(300, 200)
    t = c.create_table('chat.log', schema=day.schema, properties={'commit.retry.num-retries': '0'}); t.append(day.slice(1000, 1000)); one, two = c.load_table('chat.log'), c.load_table('chat.log'); one.append(A); n = kinds(w)['data']['files']
    try: two.append(B); v['second'] = 'accepted'
    except Exception as e: v['second'] = type(e).__name__ + ': ' + str(e)
    v['rows after the refusal'] = c.load_table('chat.log').scan().count(); v['data files on disk, in the list'] = [kinds(w)['data']['files'], len(paths(c.load_table('chat.log').scan()))]
    two.refresh(); two.append(B); v['rows after the second try'] = c.load_table('chat.log').scan().count()
    # the library's own retry (4 by default)
    t = c.create_table('chat.retry', schema=day.schema); t.append(day.slice(1000, 1000)); one, two = c.load_table('chat.retry'), c.load_table('chat.retry'); one.append(A); two.append(B); v['with the retry of the library'] = c.load_table('chat.retry').scan().count()
    # two changes of one file
    t = c.create_table('chat.same', schema=day.schema); t.append(day.slice(0, 1000)); ids = day['id'].to_pylist()
    x, y = c.load_table('chat.same').transaction(), c.load_table('chat.same').transaction(); x.delete(f'id == {ids[5]}'); y.delete(f'id == {ids[9]}'); x.commit_transaction()
    try: y.commit_transaction(); v['two deletes in one file'] = 'accepted'
    except Exception as e: v['two deletes in one file'] = type(e).__name__ + ': ' + str(e)[:300]
    v['rows after one delete'] = c.load_table('chat.same').scan().count(); c.load_table('chat.same').delete(f'id == {ids[9]}'); v['rows after both'] = c.load_table('chat.same').scan().count()
    # two programs at the same time, 20 appends of 100 rows each, five rounds
    prog = H / 'writer.py'; rounds = []
    for r in range(5):
        c.create_table(f'chat.race{r}', schema=day.schema, properties={'commit.retry.num-retries': '0'})
        ps = [subprocess.Popen([sys.executable, '-B', str(prog), str(w), f'chat.race{r}', str(WORK / 'nights' / 'messages_2025-09-01.parquet'), str(i)], stdout=subprocess.PIPE, text=True) for i in range(2)]; o = [json.loads(q.communicate()[0]) for q in ps]
        t = c.load_table(f'chat.race{r}'); rounds.append({'refused': sum(q['refused'] for q in o), 'gave up': sum(q['gave up'] for q in o), 'rows': t.scan().count(), 'versions': len(t.snapshots())})
    v['two programs, 20 appends of 100 rows each'] = rounds; save('writers', v); shutil.rmtree(w)
if 'small' in parts:
    v = {}; f = WORK / 'nights' / 'messages_2025-09-01.parquet'; day = pq.read_table(f); n = day.num_rows
    sec = [(x.hour * 3600 + x.minute * 60 + x.second) for x in day['sent_at'].to_pylist()]; Q = "SELECT sender, count(*), sum(tokens)::BIGINT FROM read_parquet({}) GROUP BY sender ORDER BY sender"
    for name, k in (('one commit', 1), ('every hour', 24), ('every five minutes', 288), ('every minute', 1440)):
        w = fresh('small'); c = catalog(w); t = c.create_table('chat.day', schema=day.schema); step = 86400 // k; by = {}
        for i, s in enumerate(sec): by.setdefault(s // step, []).append(i)
        for b in sorted(by): t.append(day.take(by[b]))
        t = c.load_table('chat.day'); fs = paths(t.scan()); cur = t.metadata_location.replace('file://', ''); snap = t.current_snapshot(); mans = snap.manifests(t.io)
        r = {'commits': len(by), 'files': len(fs), 'on disk': kinds(w), 'smallest': min(map(os.path.getsize, fs)), 'middle': sorted(map(os.path.getsize, fs))[len(fs) // 2], 'largest': max(map(os.path.getsize, fs)), 'to plan': {'files': 2 + len(mans), 'bytes': size([cur, snap.manifest_list] + [m.manifest_path for m in mans])}, 'question': read_bytes(Q.format(fs))}
        c1 = duckdb.connect(); c1.execute('SET threads=1'); ts = []
        for _ in range(5): a = time.perf_counter(); c1.execute(Q.format(fs)).fetchall(); ts.append(time.perf_counter() - a)
        r['ms, middle of 5, one thread, files in memory'] = round(sorted(ts)[2] * 1000, 1)
        if k == 1440:
            whole = t.scan().to_arrow().sort_by('id'); t.overwrite(whole); t = c.load_table('chat.day'); fs = paths(t.scan()); snap = t.current_snapshot(); mans = snap.manifests(t.io)
            r['compacted'] = {'files': len(fs), 'bytes': size(fs), 'rows': t.scan().count(), 'manifests': len(mans), 'question': read_bytes(Q.format(fs)), 'on disk': kinds(w), 'operations of the last commits': [str(s.summary.operation) for s in t.snapshots()[-2:]]}
        v[name] = r; save('small', v); shutil.rmtree(w)
if 'footer' in parts:                                       # what fills a file of one minute
    w = fresh('footer'); c = catalog(w); day = pq.read_table(WORK / 'nights' / 'messages_2025-09-01.parquet'); t = c.create_table('chat.one', schema=day.schema); v = []
    for a in range(0, 27000, 2700): t.append(day.slice(a, 19))
    for f in paths(t.scan()): z = os.path.getsize(f); foot = int.from_bytes(open(f, 'rb').read()[-8:-4], 'little') + 8; v.append([z, foot])
    save('ten files of 19 rows: bytes, footer', v); shutil.rmtree(w)
if 'lost' in parts:                                         # two jobs rewrite the same file of a plain folder; both start from the old one
    w = fresh('lost'); src = WORK / 'nights' / f'messages_{sql(f"SELECT min(sent_at)::DATE FROM '{MSG}' WHERE {HERS}")[0][0]}.parquet'; f = w / src.name; shutil.copy(src, f)
    other = sql(f"SELECT c.user_id, count(*) AS n FROM '{src}' m JOIN '{CH}' c ON c.id = m.chat_id WHERE c.user_id <> 3 GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 1")[0][0]
    of = lambda u: f"chat_id IN (SELECT id FROM '{CH}' WHERE user_id = {u})"; now = lambda: [sql(f"SELECT count(*) FROM '{f}' WHERE {of(u)}")[0][0] for u in (3, other)]; v = {'file': f.name, 'second user': other, 'messages of the two before': now()}
    for u in (3, other): con.execute(f"COPY (FROM '{f}' WHERE NOT ({of(u)})) TO '{w}/new_{u}.parquet' (FORMAT parquet, COMPRESSION zstd)")
    os.replace(w / 'new_3.parquet', f); v['after the first put'] = now(); os.replace(w / f'new_{other}.parquet', f); v['after the second put'] = now(); save('lost update in a folder', v); shutil.rmtree(w)
if 'top' in parts:                                          # one day in 1,440 commits: the table's top files, and three ways of cleaning up
    day = pq.read_table(WORK / 'nights' / 'messages_2025-09-01.parquet'); by = {}; v = {}
    for i, x in enumerate(day['sent_at'].to_pylist()): by.setdefault(x.hour * 60 + x.minute, []).append(i)
    for name, props in (('defaults', {}), ('old top files deleted', {'write.metadata.delete-after-commit.enabled': 'true'})):
        w = fresh('top'); c = catalog(w); t = c.create_table('chat.day', schema=day.schema, properties=props)
        for b in sorted(by): t.append(day.take(by[b]))
        top = sorted(w.rglob('*.metadata.json')); v[name] = {'on disk': kinds(w), 'top file after 1, 720 and 1,440 commits': [os.path.getsize([x for x in top if x.name.startswith(f'{k:05d}-')][0]) for k in (1, 720, 1440) if [x for x in top if x.name.startswith(f'{k:05d}-')]]}
        ids = [s.snapshot_id for s in t.snapshots()][:-1]; t.maintenance.expire_snapshots().by_ids(ids).commit(); t = c.load_table('chat.day'); v[name]['after expiring all but the last snapshot'] = kinds(w); v[name]['top file then'] = os.path.getsize(t.metadata_location.replace('file://', '')); save('top files', v); shutil.rmtree(w)
if 'chunks' in parts:                                       # why one day costs 1,695,496 bytes in a mixed week and 57,369 in a file of its own
    v = {}; week = [WORK / 'nights' / f'messages_2025-09-0{i}.parquet' for i in range(1, 8)]; tab = con.sql(f"SELECT *, sent_at::date AS sent_day FROM read_parquet({[str(x) for x in week]}) ORDER BY hash(id)").to_arrow_table(); w = fresh('chunks'); c = catalog(w)
    import datetime; one = tab.filter(pa.compute.equal(tab['sent_day'], datetime.date(2025, 9, 3)))
    for name, x in (('the week', tab), ('3 September', one)):
        t = c.create_table('chat.' + ('a' if x is tab else 'b'), schema=x.schema); t.append(x); f = paths(t.scan())[0]; m = pq.read_metadata(f); v[name] = {'rows': m.num_rows, 'row groups': m.num_row_groups, 'footer': m.serialized_size, 'column chunks': {m.row_group(0).column(i).path_in_schema: sum(m.row_group(g).column(i).total_compressed_size for g in range(m.num_row_groups)) for i in range(m.num_columns)}}
        for q, wh in (('with the filter on the day', "WHERE sent_at >= '2025-09-03' AND sent_at < '2025-09-04'"), ('all rows', '')): v[name][q] = read_bytes(f"SELECT count(*), sum(tokens)::BIGINT FROM '{f}' {wh}")
    save('column chunks', v); shutil.rmtree(w)
if 'users' in parts:                                        # how many users write on a day
    u = lambda w: sql(f"SELECT median(n)::INT, min(n), max(n) FROM (SELECT m.sent_at::DATE AS dd, count(DISTINCT c.user_id) AS n FROM '{WORLD}/messages.parquet' m JOIN '{WORLD}/chats.parquet' c ON c.id = m.chat_id GROUP BY 1)")[0]; save('users who write on a day (middle, least, most)', u(0))
if 'columns' in parts:                                      # a folder in which one file has a column more (DuckDB 2.0.1)
    p = fresh('columns'); v = {}; con.execute(f"COPY (SELECT 1 AS id, 6 AS tokens) TO '{p}/night_1.parquet'"); con.execute(f"COPY (SELECT 2 AS id, 5 AS tokens, 'en' AS language) TO '{p}/night_2.parquet'")
    v['the older file comes first'] = con.sql(f"FROM '{p}/*.parquet'").columns; os.rename(p / 'night_1.parquet', p / 'night_3.parquet')
    try: v['the newer file comes first'] = con.sql(f"FROM '{p}/*.parquet'").fetchall()
    except Exception as e: v['the newer file comes first'] = type(e).__name__ + ': ' + str(e).replace(str(p), '')
    v['union_by_name'] = con.sql(f"FROM read_parquet('{p}/*.parquet', union_by_name=true)").fetchall(); shutil.rmtree(p); save('columns', v)
if 'delta' in parts:
    from deltalake import DeltaTable, write_deltalake
    import importlib.util; v = {}; w = fresh('delta'); rows = pa.table({'id': list(range(1, 9)), 'user': ['Emma'] * 4 + ['Lucia', 'Emma', 'Karim', 'Karim'], 'tokens': [6, 18, 5, 18, 14, 4, 12, None]})
    for s in (0, 2, 4, 6): write_deltalake(str(w / 't'), rows.slice(s, 2), mode='append')
    d = DeltaTable(str(w / 't')); old = DeltaTable(str(w / 't')); d.delete("user = 'Lucia'"); log = sorted((w / 't' / '_delta_log').glob('*.json')); v['log'] = {f.name: [list(json.loads(l))[0] for l in f.read_text().splitlines()] for f in log}
    v['rows'] = [len(pa.table(old.to_pyarrow_dataset().to_table())), len(DeltaTable(str(w / 't')).to_pyarrow_dataset().to_table())]; v['version'] = d.version(); v['as of version 3'] = len(DeltaTable(str(w / 't'), version=3).to_pyarrow_dataset().to_table()); v['data files on disk'] = len(list((w / 't').glob('*.parquet')))
    v['vacuum, dry run, 7 days'] = len(d.vacuum()); g = d.vacuum(retention_hours=0, enforce_retention_duration=False, dry_run=False); v['vacuum, 0 hours'] = {'removed': len(g), 'left': len(list((w / 't').glob('*.parquet')))}
    save('delta', v); shutil.rmtree(w)
if 'partition' in parts:                                    # partition by a stored day column (day(sent_at) needs the package pyiceberg-core, which is not installed)
    from pyiceberg.partitioning import PartitionSpec, PartitionField
    from pyiceberg.transforms import IdentityTransform
    v = {}; week = [WORK / 'nights' / f'messages_2025-09-0{i}.parquet' for i in range(1, 8)]; tab = con.sql(f"SELECT *, sent_at::date AS sent_day FROM read_parquet({[str(x) for x in week]}) ORDER BY hash(id)").to_arrow_table()
    for name, part in (('one append of a shuffled week', False), ('the same, partitioned by day', True)):
        w = fresh('part'); c = catalog(w); t = c.create_table('chat.week', schema=tab.schema)
        if part:
            with t.update_spec() as u: u.add_field('sent_day', IdentityTransform(), 'sent_day')
        t.append(tab); t = c.load_table('chat.week'); fs = paths(t.scan(row_filter="sent_at >= '2025-09-03T00:00:00' AND sent_at < '2025-09-04T00:00:00'")); v[name] = {'files in the table': len(paths(t.scan())), 'files to open for one day': len(fs), **read_bytes(f"SELECT count(*), sum(tokens)::BIGINT FROM read_parquet({fs}, hive_partitioning=false) WHERE sent_at >= '2025-09-03' AND sent_at < '2025-09-04'")}
        shutil.rmtree(w)
    save('partition', v)
