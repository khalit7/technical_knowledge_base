"""One question of the 500, followed through exact search, the vector index and the filter; and its prices. Uses the folder that passages.py leaves (deleted at the end). Writes l17.json, part 'example'."""
from common17 import *
import re as _re
Q = np.load(DATA + 'questions.npy'); QT = json.load(open(DATA + 'questions.json')); T = json.load(open(DATA + 'texts.json')); R = {}
S = lambda v, wh='', k=10: f"SELECT id FROM passages{wh} ORDER BY embedding <=> '{v}' LIMIT {k}"
with World('blank', PORT, FOLDER + 'p', more=MORE, fresh=False) as w:
    w.run("SET maintenance_work_mem = '1GB'; DROP INDEX IF EXISTS passages_embedding; DROP INDEX IF EXISTS passages_user"); w.run('CREATE INDEX passages_embedding ON passages USING hnsw (embedding vector_cosine_ops)'); w.run('VACUUM ANALYZE passages')
    for i in [int(x) for x in sys.argv[1:]] or [64]:
        v = vec(Q[i]); e = {'question': QT[i]['q']}; rows = lambda wh='', k=10: [[r[0], float(r[1]), T[r[0] - 1][:70]] for r in w.rows(f"SELECT id, round((embedding <=> '{v}')::numeric, 3) FROM passages{wh} ORDER BY embedding <=> '{v}' LIMIT {k}")]
        w.run('SET enable_indexscan = off'); e['exact'] = rows(); e['mine exact'] = rows(' WHERE user_id = 1'); far = e['mine exact'][0][1]
        e['place of my nearest among all'] = w.one(f"SELECT 1 + COUNT(*) FROM passages WHERE embedding <=> '{v}' < (SELECT MIN(embedding <=> '{v}') FROM passages WHERE user_id = 1)"); e['place of my tenth'] = w.one(f"SELECT 1 + COUNT(*) FROM passages WHERE embedding <=> '{v}' < (SELECT MAX(d) FROM (SELECT embedding <=> '{v}' AS d FROM passages WHERE user_id = 1 ORDER BY d LIMIT 10))"); w.run('RESET enable_indexscan')
        for ef in (10, 40, 100): w.run(f'SET hnsw.ef_search = {ef}'); g, p = run(w, S(v)); e[f'ef {ef}'] = {'ids': g, 'pages': pages(p), 'found': len(set(g) & {r[0] for r in e['exact']})}
        w.run('RESET hnsw.ef_search'); W = ' WHERE user_id = 1'
        for m in ('off', 'strict_order'): w.run(f'SET hnsw.iterative_scan = {m}'); g, p = run(w, S(v, W)); e[m] = {'ids': g, 'pages': pages(p), 'found': len(set(g) & {r[0] for r in e['mine exact']}), 'plan': plan(w, S(v, W))}
        w.run('RESET hnsw.iterative_scan'); w.run('CREATE INDEX passages_user ON passages (user_id)'); w.run('ANALYZE passages'); e['both indexes'] = plan(w, S(v, W)); w.run('SET enable_indexscan = off'); e['user first'] = plan(w, S(v, W)); w.run('RESET enable_indexscan'); w.run('DROP INDEX passages_user'); R[str(i)] = e
        print(json.dumps(e, indent=1, ensure_ascii=False).replace('\\n', '\n'))
if '--keep' not in os.environ.get('L17', ''): w.remove()
save('example', R)
