"""Round 1, on the 100,000 passages (its own copy, deleted at the end). Everything through one build of the vector index.
(1) hybrid.sql as printed, with passages in place of inbox, on the 1,456 questions with a marked paragraph: $1 as typed, and through any_word.py; and with exact vectors; the word half alone; meaning alone through the index; BM25 (k1 0.9, b 0.4, from PostgreSQL's own word lists) alone and merged with the index's list.
(2) One user's search in a table cut into parts by user_id, 500 questions. (3) What happens without 'english'. Writes l17.json, part 'ways'."""
from common17 import *
import math, threading, queue
from collections import Counter, defaultdict
from any_word import any_word
Q = np.load(DATA + 'questions.npy'); QT = json.load(open(DATA + 'questions.json')); X = np.load(DATA + 'vectors.npy'); T = json.load(open(DATA + 'texts.json')); idx = [i for i, q in enumerate(QT) if q['rel']]; R = {'questions': len(idx)}
own = np.array([1] * 1000 + [2] * 10000 + [3 + i for i in range(890) for _ in range(100)]); np.random.default_rng(17).shuffle(own); HY = open(HERE + '/hybrid.sql').read().replace('inbox', 'passages').rstrip().rstrip(';')
ONE = HY[HY.index('  SELECT id, ROW'):HY.index('), nearest')]; lit = lambda s: "'" + s.replace("'", "''") + "'"
def fuse(a, b): s = Counter(); [s.update({d: 1 / (60 + r)}) for l in (a, b) for r, d in enumerate(l, 1)]; return [d for d, _ in sorted(s.items(), key=lambda x: (-x[1], x[0]))]
def copy(w, t):
    with w.conn.cursor() as c, c.copy(f'COPY {t} FROM STDIN') as cp:
        for i in range(len(T)): cp.write_row((i + 1, int(own[i]), T[i], vec(X[i])))
with World('blank', PORT, FOLDER + 'w', more=MORE) as w:
    w.run("CREATE EXTENSION vector"); w.run("SET maintenance_work_mem = '1GB'"); w.run('CREATE TABLE passages (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, body TEXT NOT NULL, embedding vector(384) STORAGE MAIN NOT NULL)'); copy(w, 'passages')
    w.run('CREATE INDEX passages_embedding ON passages USING hnsw (embedding vector_cosine_ops)'); w.run("CREATE INDEX passages_words ON passages USING gin (to_tsvector('english', body))"); w.run('VACUUM ANALYZE passages')
    def many(sql, before=''):
        out = [None] * len(idx); q = queue.Queue(); [q.put(a) for a in range(len(idx))]
        def go():
            c = w.connect(); before and c.execute(before)
            while True:
                try: a = q.get_nowait()
                except queue.Empty: c.close(); return
                out[a] = [r[0] for r in c.execute(sql(QT[idx[a]]['q'], vec(Q[idx[a]]))).fetchall()]
        t = [threading.Thread(target=go) for _ in range(7)]; [x.start() for x in t]; [x.join() for x in t]; return out
    f = lambda q: lambda t, v: q.replace('$1', lit(t)).replace('$2', lit(v)); g = lambda q: lambda t, v: q.replace('$1', lit(any_word(t))).replace('$2', lit(v)); L = {}; t0 = time.time()
    W1 = many(f(ONE)); L['meaning, index'] = many(f('SELECT id FROM passages ORDER BY embedding <=> $2 LIMIT 10')); near = many(f('SELECT id FROM passages ORDER BY embedding <=> $2 LIMIT 50')); L['merged, as typed'] = many(f(HY)); print(round(time.time() - t0), flush=True)
    W2 = many(g(ONE)); L['merged, any word'] = many(g(HY)); print(round(time.time() - t0), flush=True); L['merged, any word, exact vectors'] = many(g(HY), 'SET enable_indexscan = off'); print(round(time.time() - t0), flush=True)
    L['words, any word'] = W2; R['no hit by words, as typed'] = sum(not x for x in W1); R['no hit by words, any word'] = sum(not x for x in W2)
    p = w.rows('EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ' + g(HY)(QT[64]['q'], vec(Q[64])))[0][0][0]['Plan']; R['way of the statement'] = way(p)
    k = "SELECT COUNT(*) FROM passages WHERE to_tsvector({}body) @@ to_tsquery('english', 'estuary')"; R["without 'english'"] = {a: [way(r[1]), pages(r[1])] for a, r in (('with', run(w, k.format("'english', "))), ('without', run(w, k.format(''))))}
    # BM25 from PostgreSQL's lists, as in quality.py
    post, length = defaultdict(list), {}
    for i, ws in w.rows("SELECT id, (SELECT json_agg(json_build_array(lexeme, cardinality(positions))) FROM unnest(to_tsvector('english', body))) FROM passages"):
        length[i] = sum(n for _, n in ws or []); [post[t].append((i, n)) for t, n in ws or []]
    avg = sum(length.values()) / len(length); n = len(length); bm = []
    for i in idx:
        s = Counter()
        for t in w.one("SELECT tsvector_to_array(to_tsvector('english', %s))", [QT[i]['q']]):
            po = post.get(t, []); idf = math.log(1 + (n - len(po) + .5) / (len(po) + .5))
            for d, tf in po: s[d] += idf * tf * 1.9 / (tf + .9 * (.6 + .4 * length[d] / avg))
        bm.append([d for d, _ in sorted(s.items(), key=lambda x: (-x[1], x[0]))[:50]])
    L['BM25'] = bm; L['BM25 and meaning, index'] = [fuse(a, b) for a, b in zip(bm, near)]
    ok = {k: np.array([bool(set(l[:10]) & set(QT[i]['rel'])) for l, i in zip(v, idx)]) for k, v in L.items()}; R['found in the first ten'] = {k: [int(v.sum()), round(100 * float(v.mean()), 1)] for k, v in ok.items()}
    b, m, h = ok['BM25'], ok['meaning, index'], ok['BM25 and meaning, index']; R['BM25 misses'] = int((~b).sum()); R['of these meaning finds'] = int((~b & m).sum()); R['merged against BM25: won, lost'] = [int((h & ~b).sum()), int((b & ~h).sum())]
    print(json.dumps(R, indent=1), flush=True)
    # one table in parts
    w.run('CREATE TABLE parts (id INTEGER NOT NULL, user_id INTEGER NOT NULL, body TEXT NOT NULL, embedding vector(384) STORAGE MAIN NOT NULL, PRIMARY KEY (user_id, id)) PARTITION BY LIST (user_id)')
    for a in ('parts_1 PARTITION OF parts FOR VALUES IN (1)', 'parts_2 PARTITION OF parts FOR VALUES IN (2)', 'parts_rest PARTITION OF parts DEFAULT'): w.run('CREATE TABLE ' + a)
    copy(w, 'parts'); w.run('CREATE INDEX parts_embedding ON parts USING hnsw (embedding vector_cosine_ops)'); w.run('CREATE INDEX parts_user ON parts (user_id)'); w.run('VACUUM ANALYZE parts'); R['parts'] = {}; S = X @ Q[:500].T
    for u in (1, 2, 3):
        mine = np.nonzero(own == u)[0]; hit, pg = [], []
        for a in range(500):
            got, p = run(w, f"SELECT id FROM parts WHERE user_id = {u} ORDER BY embedding <=> '{vec(Q[a])}' LIMIT 10"); true = mine[np.argsort(-S[mine, a], kind='stable')[:10]] + 1; hit.append(len(set(got) & set(true.tolist()))); pg.append(pages(p))
        R['parts'][u] = {'right': round(float(np.mean(hit)), 2), 'pages': round(float(np.mean(pg))), 'way': way(p)}
    print(R['parts'])
w.remove(); save('ways', R)
