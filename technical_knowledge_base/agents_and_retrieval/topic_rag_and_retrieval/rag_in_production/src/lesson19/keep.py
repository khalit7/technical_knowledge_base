"""One edit, the window, one deletion and row security, on a real PostgreSQL (server.py). CPU only (MiniLM, 4 threads), about 12 minutes, most of it waiting for a clock.
  OMP_NUM_THREADS=4 HF_HUB_OFFLINE=1 nice -n 15 python -B keep.py [edit window delete cleanup access race second]     writes out/keep.json, one key per part"""
import hashlib, json, os, random, statistics as st, subprocess, sys, threading, time
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../../../src/world')
import numpy as np, torch, ragw as W, norvane as V, server as S
from sync import sync
torch.set_num_threads(4); M = W.encoder('minilm'); MODEL = 'minilm'; lock = threading.Lock()
def embed(text):
    with lock: return '[' + ','.join(f'{x:.7g}' for x in W.encode(M, [text])[0]) + ']'
out = json.load(open('out/keep.json')) if os.path.exists('out/keep.json') else {}
SCHEMA = """DROP TABLE IF EXISTS notes, passages, changes CASCADE;
CREATE TABLE notes (name text PRIMARY KEY, title text, body text, readers text);
CREATE TABLE passages (note text PRIMARY KEY, hash text, readers text, body text, vec vector(384));"""
def fill(c, L):
    c.execute(SCHEMA)
    for n in L.values(): c.execute('INSERT INTO notes VALUES (%s, %s, %s, %s)', (n['name'], n['title'], n['text'], n['readers']))
SEARCH = "SELECT note, body FROM passages WHERE readers = ANY (%s) ORDER BY vec <=> %s::vector LIMIT 3"
def edit():
    L0, L1 = V.library(0), V.library(1); r = {}
    with S.connect() as c:
        fill(c, L0); t = time.perf_counter(); r['first pass'] = sync(c, embed, MODEL); r['first pass, seconds'] = time.perf_counter() - t
        r['second pass, nothing changed'] = sync(c, embed, MODEL)
        q = V.SECOND['travel']; qv = embed(q); see = lambda: c.execute(SEARCH, (['everyone'], qv)).fetchall()
        h = lambda: c.execute("SELECT hash FROM passages WHERE note = 'travel'").fetchone()[0]
        r['question'] = q; r['before'] = see(); r['hash before'] = h(); old = c.execute("SELECT vec::text FROM passages WHERE note = 'travel'").fetchone()[0]
        c.execute("UPDATE notes SET body = %s WHERE name = 'travel'", (L1['travel']['text'],)); r['source changed, passages not'] = see()
        t = time.perf_counter(); r['pass after the edit'] = sync(c, embed, MODEL); r['pass after the edit, seconds'] = time.perf_counter() - t; r['after'] = see(); r['hash after'] = h()
        new = c.execute("SELECT vec::text FROM passages WHERE note = 'travel'").fetchone()[0]; a, b, x = (np.array(json.loads(v)) for v in (old, new, qv))
        r['cosine of the note before and after the edit'] = float(a @ b); r['cosine with the question, before and after'] = [float(x @ a), float(x @ b)]
        # a note whose readers change, and one whose subject changes
        c.execute("UPDATE notes SET readers = 'management' WHERE name = 'budget'"); r['readers changed'] = sync(c, embed, MODEL)
        c.execute("DELETE FROM notes WHERE name = 'contact'"); r['note deleted'] = sync(c, embed, MODEL)
        ts = [];
        for _ in range(50): t = time.perf_counter(); embed(L1['travel']['title'] + '. ' + L1['travel']['text']); ts.append(time.perf_counter() - t)
        r['one embedding, median ms'] = 1000 * st.median(ts)
    out['edit'] = r
def window():
    """40 notes are edited, each once, at random moments. For every edit: how long until the table of passages holds the new text? A reader of the table looks every 5 ms."""
    L0, L1 = V.library(0), V.library(1); names = [n for n in L0 if n != 'contact']; rng = random.Random(1); r = {}
    def go(mode, seconds, bulk=0):
        with S.connect() as c:
            fill(c, L0); sync(c, embed, MODEL)
            c.execute("""CREATE TABLE changes (id bigserial PRIMARY KEY, note text);
              CREATE OR REPLACE FUNCTION put() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN INSERT INTO changes (note) VALUES (NEW.name); PERFORM pg_notify('notes', NEW.name); RETURN NEW; END $$;
              CREATE TRIGGER put AFTER INSERT OR UPDATE ON notes FOR EACH ROW EXECUTE FUNCTION put()""")
        stop = threading.Event(); passes = []
        def one(c, name):
            title, body, readers = c.execute('SELECT title, body, readers FROM notes WHERE name = %s', (name,)).fetchone(); t = f'{title}. {body}'; h = hashlib.sha256(f'{MODEL}|{readers}|{t}'.encode()).hexdigest()
            c.execute('INSERT INTO passages VALUES (%s, %s, %s, %s, %s) ON CONFLICT (note) DO UPDATE SET hash = EXCLUDED.hash, readers = EXCLUDED.readers, body = EXCLUDED.body, vec = EXCLUDED.vec', (name, h, readers, t, embed(t)))
        def worker():
            with S.connect() as c:
                if mode == 'queue': c.execute('LISTEN notes')
                while not stop.is_set():
                    if mode == 'queue':
                        while True:
                            x = c.execute('SELECT id, note FROM changes ORDER BY id LIMIT 1').fetchone()
                            if not x: break
                            one(c, x[1]); c.execute('DELETE FROM changes WHERE id = %s', (x[0],))
                        for _ in c.notifies(timeout=0.5, stop_after=1): pass
                    else: t = time.time(); sync(c, embed, MODEL); passes.append(time.time() - t); stop.wait(max(0, mode - (time.time() - t)))
        edits = sorted((rng.uniform(1, seconds), n) for n in rng.sample(names, 40)) if not bulk else [(1.0, 'travel')]
        th = threading.Thread(target=worker); th.start(); start = time.time(); done, seen = {}, {}
        with S.connect() as c:
            if bulk:
                s = W.scifact(); ids = list(s.docs)[:bulk]
                with c.transaction():
                    for i in ids: c.execute("INSERT INTO notes VALUES (%s, %s, %s, 'everyone')", ('import ' + i, s.docs[i]['title'], s.docs[i]['text']))
            todo = list(edits)
            while len(seen) < len(edits):
                now = time.time() - start
                while todo and todo[0][0] <= now:
                    n = todo.pop(0)[1]; new = L1[n]['text'] if L1[n]['text'] != L0[n]['text'] else L0[n]['text'] + ' (Second edition.)'
                    c.execute('UPDATE notes SET body = %s WHERE name = %s', (new, n)); done[n] = (time.time(), new)
                for n, (t, new) in list(done.items()):
                    if n not in seen and c.execute('SELECT body FROM passages WHERE note = %s', (n,)).fetchone()[0].endswith(new): seen[n] = time.time() - t
                time.sleep(.005)
        stop.set(); th.join(); w = sorted(seen.values()); q = lambda p: w[min(len(w) - 1, int(p * len(w)))]
        r[f'{mode}' + (f', {bulk} documents ahead' if bulk else '')] = x = {'edits': len(w), 'mean': st.mean(w), 'median': st.median(w), 'longest': w[-1], 'shortest': w[0], 'all': [round(v, 3) for v in w]}
        print(mode, bulk, {k: v for k, v in x.items() if k != 'all'}, flush=True)
    go('queue', 40); go('queue', 1, bulk=2000); go(10, 60); go(60, 300); out['window'] = r
def delete(extra=False):
    """One note must be forgotten. After each step: where do its words still stand? Files are read after CHECKPOINT."""
    import glob, gzip
    L0 = V.library(0); mark = b'Robin Falk'; r = []
    with S.connect() as c:
        fill(c, L0); s = W.scifact(); ids, X = W.vectors('scifact', 'minilm', 'docs')
        sync(c, embed, MODEL)
        for i, x in list(zip(ids, X))[:2000]: c.execute("INSERT INTO passages VALUES (%s, 'x', 'everyone', %s, %s)", ('import ' + i, s.texts[i], '[' + ','.join(f'{v:.7g}' for v in x) + ']'))
        c.execute('CREATE INDEX passages_vec ON passages USING hnsw (vec vector_cosine_ops)'); c.execute("CREATE INDEX passages_words ON passages USING gin (to_tsvector('english', body))")
        q = V.PERSON[4]; qv = embed(q); vb = np.array(json.loads(c.execute("SELECT vec::text FROM passages WHERE note = 'contact'").fetchone()[0]), np.float32)[:8].tobytes()
        hits = c.execute(SEARCH, (['everyone'], qv)).fetchall(); assert hits[0][0] == 'contact'
        answer = next(a for p, a in zip(json.load(open('out/prompts.json'))['prompts'], json.load(open('out/answers.json'))['answers']) if p['how'] == 'before the deletion'); H = S.H + '/del'; os.makedirs(H, exist_ok=True)
        cache = {q: answer}; log = json.dumps({'question': q, 'passages': [b for _, b in hits], 'answer': answer}).encode()
        open(H + '/backup.sql', 'w').write(S.run(S.B + 'pg_dump', '-h', '127.0.0.1', '-p', str(S.PORT), '-U', 'postgres', 'rag'))
        def files(rel):
            c.execute('CHECKPOINT'); p = S.DATA + '/' + c.execute('SELECT pg_relation_filepath(%s)', (rel,)).fetchone()[0]; return b''.join(open(f, 'rb').read() for f in sorted(glob.glob(p) + glob.glob(p + '.*')))
        def look(step):
            w = lambda sql, *a: c.execute(sql, a).fetchone()[0]
            c.execute("SET enable_seqscan = on"); near = [n for n, _ in c.execute(SEARCH, (['everyone'], qv)).fetchall()]
            t, i, k, g = files('passages'), files('passages_vec'), files('notes'), files('passages_words')
            r.append({'step': step, 'source': w("SELECT count(*) FROM notes WHERE body LIKE '%%Robin Falk%%'"), 'found by the search': 'contact' in near, 'rows of the passages table': w("SELECT count(*) FROM passages WHERE body LIKE '%%Robin Falk%%'"),
                      'found by its words': w("SELECT count(*) FROM passages WHERE to_tsvector('english', body) @@ to_tsquery('english', 'robin & falk')"), 'answer cache': sum('Robin' in v for v in cache.values()), 'log': log.count(mark) > 0, 'backup': mark in open(H + '/backup.sql', 'rb').read(),
                      'file of notes': k.count(mark), 'file of passages': t.count(mark), 'vector in the file of passages': t.count(vb), 'vector in the file of the vector index': i.count(vb), 'word in the file of the word index': g.count(b'falk'), 'write-ahead log': sum(open(f, 'rb').read().count(mark) for f in glob.glob(S.DATA + '/pg_wal/0*'))})
            print(r[-1], flush=True)
        look('before'); c.execute("DELETE FROM notes WHERE name = 'contact'"); look('deleted in the handbook'); c.execute("DELETE FROM passages WHERE note = 'contact'"); look('the sync has run')
        out['asked again after the sync'] = {'from the cache': cache.get(q), 'the search now brings': [n for n, _ in c.execute(SEARCH, (['everyone'], qv)).fetchall()]}
        c.execute('VACUUM notes'); c.execute('VACUUM passages'); look('VACUUM')
        if extra: c.execute('VACUUM (INDEX_CLEANUP ON) passages'); look('VACUUM that is told to clean the indexes'); out['delete, indexes cleaned'] = r[-1]; return
        c.execute('VACUUM FULL notes'); c.execute('VACUUM FULL passages'); look('VACUUM FULL')
    out['delete'] = r
def cleanup():
    """Why did VACUUM leave the vector in its index? Its default skips the indexes when few rows are dead. The same deletion again, and then a VACUUM that is told not to skip them."""
    delete(extra=True)
def access():
    """Row security on the passages table: who gets what?"""
    L0 = V.library(0); r = {}; q = 'How much does a test engineer at Norvane earn?'
    with S.connect() as c:
        fill(c, L0); sync(c, embed, MODEL); c.execute("DROP ROLE IF EXISTS wren_app; CREATE ROLE wren_app LOGIN; DROP ROLE IF EXISTS keeper; CREATE ROLE keeper LOGIN; ALTER TABLE passages OWNER TO keeper; GRANT SELECT ON passages TO wren_app; GRANT ALL ON SCHEMA public TO keeper")
        qv = embed(q); ALL = 'SELECT note FROM passages ORDER BY vec <=> %s::vector LIMIT 3'
        def see(who, groups):
            with S.connect(who) as d:
                if groups is not None: d.execute("SELECT set_config('app.readers', %s, false)", (groups,))
                return {'rows it can count': d.execute('SELECT count(*) FROM passages').fetchone()[0], 'three best': [x[0] for x in d.execute(ALL, (qv,)).fetchall()]}
        r['no row security'] = see('wren_app', 'everyone'); c.execute('ALTER TABLE passages ENABLE ROW LEVEL SECURITY'); r['switched on, no policy'] = see('wren_app', 'everyone')
        c.execute("CREATE POLICY may_read ON passages FOR SELECT USING (readers = ANY (string_to_array(current_setting('app.readers', true), ',')))")
        r['policy, Noa'] = see('wren_app', 'everyone'); r['policy, Ada'] = see('wren_app', 'everyone,management'); r['policy, nobody set'] = see('wren_app', None); r['policy, owner of the table'] = see('keeper', 'everyone')
        c.execute('ALTER TABLE passages FORCE ROW LEVEL SECURITY'); r['policy forced, owner'] = see('keeper', 'everyone'); r['policy forced, superuser'] = see('postgres', 'everyone')
        # filter after the search instead of inside it: how many passages are left for the 40 open questions?
        left = []
        for n, w, x in V.OPEN_Q: left.append(sum(b == 'everyone' for b, in c.execute('SELECT readers FROM passages ORDER BY vec <=> %s::vector LIMIT 3', (embed(x),)).fetchall()))
        r['left of three when the filter comes after the search'] = left
    out['access'] = r
def race():
    """Two passes at once. Pass A has read the notes; in the middle of it two notes change and a whole pass B runs; then A goes on with what it had read."""
    L0 = V.library(0); r = {}
    with S.connect() as a, S.connect() as b:
        fill(a, L0); at = [0]
        def slow(text):
            at[0] += 1
            if at[0] == 1:
                b.execute("UPDATE notes SET readers = 'management' WHERE name = 'budget'"); b.execute("DELETE FROM notes WHERE name = 'contact'"); r['pass B, whole'] = sync(b, embed, MODEL); look('after B')
            return embed(text)
        def look(step): r[step] = {'readers of budget': b.execute("SELECT readers FROM passages WHERE note = 'budget'").fetchall(), 'rows of contact': b.execute("SELECT count(*) FROM passages WHERE note = 'contact'").fetchone()[0]}
        r['pass A, whole'] = sync(a, slow, MODEL); look('after A'); r['next pass'] = sync(a, embed, MODEL); look('after the next pass')
        # a crash in the middle: the program stops at the 26th vector; the next pass finishes
        fill(a, L0); n = [0]
        def dies(text):
            n[0] += 1
            if n[0] == 26: raise RuntimeError
            return embed(text)
        try: sync(a, dies, MODEL)
        except RuntimeError: pass
        r['rows after the crash'] = a.execute('SELECT count(*) FROM passages').fetchone()[0]; r['pass after the crash'] = sync(a, embed, MODEL)
    out['race'] = r
def second():
    """The new model fills a second table with the same program; an edit in between reaches both tables."""
    E = W.encoder('bge'); new = lambda text: '[' + ','.join(f'{x:.7g}' for x in W.encode(E, [text])[0]) + ']'; L0, L1 = V.library(0), V.library(1); r = {}
    with S.connect() as c:
        fill(c, L0); sync(c, embed, MODEL); c.execute('CREATE TABLE passages_new (LIKE passages INCLUDING ALL)'); old = c.execute('SELECT * FROM passages ORDER BY note').fetchall()
        r['new model, second table'] = sync(c, new, 'bge', 'passages_new'); r['first table untouched'] = c.execute('SELECT * FROM passages ORDER BY note').fetchall() == old
        c.execute("UPDATE notes SET body = %s WHERE name = 'travel'", (L1['travel']['text'],)); r['after an edit, old model'] = sync(c, embed, MODEL); r['after an edit, new model'] = sync(c, new, 'bge', 'passages_new')
        r['new model, first table'] = sync(c, new, 'bge')
    out['second'] = r
if __name__ == '__main__':
    out['versions'] = S.start()
    for p in sys.argv[1:] or ['edit', 'window', 'delete', 'cleanup', 'access', 'race', 'second']: globals()[p](); json.dump(out, open('out/keep.json', 'w'), indent=1, ensure_ascii=False); print('done', p, flush=True)
