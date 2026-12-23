"""Words, meaning and both, on real questions whose answer is known: is a marked paragraph among the first ten? The questions are HotpotQA's test questions that have a marked paragraph among our 100,000 (this many: N).
Words: any word of the question, ranked by ts_rank in PostgreSQL; and the same matches ranked by BM25 (k1 0.9, b 0.4), computed here from PostgreSQL's own word lists. Meaning: exact search. Both: reciprocal rank fusion of the first 50 of each.
Uses the folder that passages.py leaves. Writes l17.json, part 'quality'."""
from common17 import *
import math
from collections import Counter, defaultdict
Q = np.load(DATA + 'questions.npy'); QT = json.load(open(DATA + 'questions.json')); X = np.load(DATA + 'vectors.npy'); idx = [i for i, q in enumerate(QT) if q['rel']]; R = {'questions': len(idx)}
with World('blank', PORT, FOLDER + 'p', more=MORE, fresh=False) as w:
    w.run("SET maintenance_work_mem = '1GB'; DROP TABLE IF EXISTS pw"); w.run("CREATE TABLE pw AS SELECT id, to_tsvector('english', body) AS words FROM passages WHERE id <= 100000"); w.run('CREATE INDEX pw_words ON pw USING gin (words)'); w.run('VACUUM ANALYZE pw')
    post, length = defaultdict(list), {}
    for i, ws in w.rows('SELECT id, (SELECT json_agg(json_build_array(lexeme, cardinality(positions))) FROM unnest(words)) FROM pw'):
        length[i] = sum(n for _, n in ws or [])
        for t, n in ws or []: post[t].append((i, n))
    avg = sum(length.values()) / len(length); n = len(length); R['words per passage'] = round(avg, 1); R['different words'] = len(post)
    lists = {'words, ts_rank': [], 'words, BM25': [], 'meaning': []}; none = 0; hits = []
    for a, i in enumerate(idx):
        ws = w.one("SELECT tsvector_to_array(to_tsvector('english', %s))", [QT[i]['q']]); q = ' | '.join("'" + t.replace("'", "''") + "'" for t in ws)
        lists['words, ts_rank'].append([r[0] for r in w.rows('SELECT id FROM pw WHERE words @@ %s::tsquery ORDER BY ts_rank(words, %s::tsquery) DESC, id LIMIT 50', [q, q])])
        none += w.one("SELECT NOT EXISTS (SELECT FROM pw WHERE words @@ plainto_tsquery('english', %s))", [QT[i]['q']]); s = Counter()
        for t in ws:
            p = post.get(t, []); idf = math.log(1 + (n - len(p) + .5) / (len(p) + .5))
            for d, tf in p: s[d] += idf * tf * 1.9 / (tf + .9 * (.6 + .4 * length[d] / avg))
        lists['words, BM25'].append([d for d, _ in sorted(s.items(), key=lambda x: (-x[1], x[0]))[:50]]); hits.append(len(s))
    w.run('DROP TABLE pw')
V = X @ Q[idx].T; lists['meaning'] = [(np.argsort(-V[:, a], kind='stable')[:50] + 1).tolist() for a in range(len(idx))]
def fuse(a, b): s = Counter(); [s.update({d: 1 / (60 + r)}) for l in (a, b) for r, d in enumerate(l, 1)]; return [d for d, _ in sorted(s.items(), key=lambda x: (-x[1], x[0]))]
lists['both, ts_rank and meaning'] = [fuse(a, b) for a, b in zip(lists['words, ts_rank'], lists['meaning'])]; lists['both, BM25 and meaning'] = [fuse(a, b) for a, b in zip(lists['words, BM25'], lists['meaning'])]
ok = {k: np.array([bool(set(l[:10]) & set(QT[i]['rel'])) for l, i in zip(v, idx)]) for k, v in lists.items()}; R['found in the first ten'] = {k: int(v.sum()) for k, v in ok.items()}
R['only by BM25'] = int((ok['words, BM25'] & ~ok['meaning']).sum()); R['only by meaning'] = int((ok['meaning'] & ~ok['words, BM25']).sum()); R['no passage has every word'] = int(none); R['passages with any word, median'] = int(np.median(hits))
rng = np.random.default_rng(1); B = rng.integers(0, len(idx), (4000, len(idx)))
for a, b in (('both, BM25 and meaning', 'meaning'), ('both, BM25 and meaning', 'words, BM25'), ('both, ts_rank and meaning', 'meaning'), ('words, BM25', 'words, ts_rank')):
    d = ok[a].astype(int) - ok[b].astype(int); R[f'{a} minus {b}, points and 95% range'] = [round(float(x) * 100, 1) for x in (d.mean(), *np.percentile(d[B].mean(1), [2.5, 97.5]))]
save('quality', R); print(json.dumps(R, indent=1))
