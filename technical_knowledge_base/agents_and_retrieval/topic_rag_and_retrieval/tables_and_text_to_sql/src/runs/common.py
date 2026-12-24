"""Shared by the runs: read-only databases, how a schema is shown, the prompt, the model, how an answer is counted."""
import collections, csv, glob, io, itertools, json, os, re, sqlite3, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(1, os.path.expanduser('~/kb_data/rag/l18/lib')); sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../src/world'))
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BIG = os.path.expanduser('~/kb_data/rag/l18'); OUT = HERE + '/out'
BIRD = BIG + '/bird/dev_databases'
def db_file(db): return BIG + '/wren.sqlite' if db == 'wren' else f'{BIRD}/{db}/{db}.sqlite'
DBS = ['california_schools', 'card_games', 'codebase_community', 'debit_card_specializing', 'european_football_2', 'financial', 'formula_1', 'student_club', 'superhero', 'thrombosis_prediction', 'toxicology']

# ---- the database: read only, a time limit, a row limit
def run_sql(db, query, seconds=30, rows=200000):
    """-> (list of rows, None) or (None, error message)"""
    con = sqlite3.connect(f'file:{db_file(db)}?mode=ro', uri=True); con.text_factory = lambda b: b.decode('utf8', 'replace')
    con.execute('PRAGMA query_only=ON'); end = time.time() + seconds; con.set_progress_handler(lambda: time.time() > end, 20000)
    try: r = con.execute(query).fetchmany(rows); return r, None
    except Exception as e: return None, str(e)
    finally: con.close()

# ---- the schema as text
def tables(db):
    con = sqlite3.connect(f'file:{db_file(db)}?mode=ro', uri=True); con.text_factory = lambda b: b.decode('utf8', 'replace'); out = {}
    for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid").fetchall():
        cols = [(c[1], c[2], c[5]) for c in con.execute(f'PRAGMA table_info("{t}")')]; fk = [(f[3], f[2], f[4]) for f in con.execute(f'PRAGMA foreign_key_list("{t}")')]
        out[t] = {'cols': cols, 'fk': fk[::-1]}
    con.close(); return out
def examples(db):
    """The three most frequent values of each column (of its first 200,000 rows), cut at 40 characters. Kept in <BIG>/examples_<db>.json."""
    f = f'{BIG}/examples_{db}.json'
    if os.path.exists(f): return json.load(open(f))
    con = sqlite3.connect(f'file:{db_file(db)}?mode=ro', uri=True); con.text_factory = lambda b: b.decode('utf8', 'replace'); out = {}
    for t, x in tables(db).items():
        for c, _, _ in x['cols']:
            v = [r[0] for r in con.execute(f'SELECT "{c}" FROM (SELECT "{c}" FROM "{t}" LIMIT 200000) WHERE "{c}" IS NOT NULL AND "{c}"<>\'\' GROUP BY 1 ORDER BY COUNT(*) DESC, 1 LIMIT 3')]
            out[f'{t}.{c}'] = [(s if len(s) <= 40 else s[:40] + '...') if isinstance(s := (a if isinstance(a, (int, float)) else str(a).replace('\n', ' ')), str) else s for a in v]
    con.close(); json.dump(out, open(f, 'w')); return out
def descriptions(db):
    out = {}
    for f in glob.glob(f'{BIRD}/{db}/database_description/*.csv'):
        t = os.path.basename(f)[:-4]; raw = open(f, 'rb').read(); s = raw.decode('utf-8-sig', 'replace')
        for r in csv.DictReader(io.StringIO(s)):
            r = {(k or '').strip(): ' '.join((v or '').split()) for k, v in r.items() if isinstance(v, str)}
            c = r.get('original_column_name', ''); d = '; '.join(x for x in [r.get('column_description', ''), r.get('value_description', '')] if x); out[f'{t}.{c}'.lower()] = d[:200]
    return out
q = lambda n: n if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', n) and n.lower() not in ('order', 'group', 'table', 'index', 'set', 'from', 'to', 'by') else f'`{n}`'
def schema(db, values=False, describe=False, only=None, name_db=False):
    T = tables(db); V = examples(db) if values else {}; D = descriptions(db) if describe else {}; out = []
    for t, x in T.items():
        if only is not None and t not in only: continue
        pk = [c for c, _, p in x['cols'] if p]; lines = []
        for c, ty, p in x['cols']:
            s = f'  {q(c)} {ty}'.rstrip() + (' PRIMARY KEY' if pk == [c] else ''); note = []
            if V.get(f'{t}.{c}'): note.append('e.g. ' + ', '.join(repr(v) if isinstance(v, str) else str(v) for v in V[f'{t}.{c}']))
            if D.get(f'{t}.{c}'.lower()): note.append(D[f'{t}.{c}'.lower()])
            lines.append((s, '  -- ' + '; '.join(note) if note else ''))
        if len(pk) > 1: lines.append((f"  PRIMARY KEY ({', '.join(map(q, pk))})", ''))
        for a, rt, b in x['fk']: lines.append((f"  FOREIGN KEY ({q(a)}) REFERENCES {q(rt)}({q(b) if b else ''})", ''))
        body = '\n'.join(s + (',' if i < len(lines) - 1 else '') + n for i, (s, n) in enumerate(lines))
        out.append(f"CREATE TABLE {q(t)} (" + (f'  -- database {db}' if name_db else '') + f'\n{body}\n);')
    return '\n'.join(out)

# ---- the prompt
def sql_prompt(question, shown='', note=''):
    return ((f'The database has these tables:\n\n{shown}\n\n' if shown else '') + (f'Note: {note}\n\n' if note else '') + f'Question: {question}\n\n'
            'Write one SQLite query that answers the question. Return only the query, between ```sql and ```.')
def sql_of(answer):
    m = re.findall(r'```(?:sql|sqlite)?\s*\n?(.*?)```', answer, re.S | re.I)
    if m: return m[-1].strip()
    m = re.search(r'```(?:sql|sqlite)?\s*(.*)', answer, re.S | re.I) or re.search(r'\b((?:SELECT|WITH)\b.*)', answer, re.S | re.I); return m[1].strip() if m else answer.strip()

# ---- the model: the server that gpu.sh starts
def ask(messages, temperature=0, seed=0, max_tokens=700):
    if isinstance(messages, str): messages = [{'role': 'user', 'content': messages}]
    b = json.dumps({'model': 'wren', 'messages': messages, 'temperature': temperature, 'seed': seed, 'max_tokens': max_tokens}).encode()
    r = json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:8018/v1/chat/completions', b, {'Content-Type': 'application/json'}), timeout=900))
    c = r['choices'][0]; return {'text': c['message']['content'], 'read': r['usage']['prompt_tokens'], 'written': r['usage']['completion_tokens'], 'finish': c['finish_reason']}
def ask_all(ms, workers=32, **k):
    with ThreadPoolExecutor(workers) as ex: return list(ex.map(lambda m: ask(m, **k), ms))
def save(name, x): json.dump(x, open(f'{BIG}/out/{name}.json', 'w'), ensure_ascii=False); print('wrote', name, flush=True)
def load(name): return json.load(open(f'{BIG}/out/{name}.json'))

# ---- counting
def same(a, b):
    """BIRD's rule: the same set of rows, the columns in the same order."""
    return a is not None and b is not None and set(a) == set(b)
def _n(v):
    if isinstance(v, bool) or v is None: return v
    if isinstance(v, (int, float)): return float(f'{v:.4g}') if v == v and abs(v) != float('inf') else str(v)
    s = str(v).strip().lower()
    try: return float(f'{float(s):.4g}')
    except ValueError: return s
def close(a, gold):
    """Looser: numbers to 4 significant digits, columns in any order, extra columns allowed."""
    if a is None or gold is None: return False
    A = [tuple(map(_n, r)) for r in a]; G = {tuple(map(_n, r)) for r in gold}
    if not A or not G: return not A and not G
    n, m = len(A[0]), len(next(iter(G)))
    if m > n: return False
    cols = [[j for j in range(n) if {r[j] for r in A} == {g[i] for g in G}] for i in range(m)]
    for p in itertools.islice(itertools.product(*cols), 200):
        if len(set(p)) == m and {tuple(r[j] for j in p) for r in A} == G: return True
    return False
def rng(x, groups=None, n=10000, seed=0):
    """Mean of x, with the range that holds the middle 95% of the means when questions (or whole groups) are drawn again."""
    x = np.asarray(x, float); r = np.random.default_rng(seed)
    if groups is None: m = x[r.integers(0, len(x), (n, len(x)))].mean(1)
    else:
        g = np.unique(groups, return_inverse=True)[1]; S = np.bincount(g, x); N = np.bincount(g); w = r.multinomial(len(N), np.ones(len(N)) / len(N), n); m = (w @ S) / (w @ N)
    return [round(float(v), 4) for v in (x.mean(), *np.quantile(m, [.025, .975]))]

def bird():
    f = BIG + '/raw/arcwise_plat_full_with_diff.json'; return [dict(id=int(x['question_id']), db=x['db_id'], question=x['question'], note=(x['evidence'] or '').strip(), sql=x['SQL']) for x in json.load(open(f))]
def bird_old():
    """The same questions before the correction, as the corrected file records them."""
    return {int(x['question_id']): dict(question=x.get('original_question', x['question']), note=(x.get('original_evidence', x['evidence']) or '').strip(), sql=x.get('original_SQL', x['SQL'])) for x in json.load(open(BIG + '/raw/arcwise_plat_full_with_diff.json'))}
def gold(which='new'):
    """The references' rows, once and for all (some take a minute): <BIG>/gold_<which>.json"""
    f = f'{BIG}/gold_{which}.json'
    if not os.path.exists(f):
        B = bird(); O = bird_old(); g = {}
        for x in B:
            t = time.time(); r, e = run_sql(x['db'], x['sql'] if which == 'new' else O[x['id']]['sql'], 300); g[x['id']] = {'rows': r, 'error': e, 'seconds': round(time.time() - t, 2)}
        json.dump(g, open(f, 'w'))
    return {int(k): dict(v, rows=None if v['rows'] is None else [tuple(r) for r in v['rows']]) for k, v in json.load(open(f)).items()}
def run_many(items, seconds=30, workers=4):
    """items: (db, query); one process for each worker, so that a slow query does not hold up the others"""
    from multiprocessing import Pool
    with Pool(workers) as p: return p.starmap(run_sql, [(d, s, seconds) for d, s in items], chunksize=4)
def clean(x): return None if x is None else [tuple(r) for r in x]
if __name__ == '__main__':   # the tests of the counting
    assert same([(1,), (2,)], [(2,), (1,), (1,)]) and not same([(1, 'a')], [('a', 1)]) and close([('a', 1.00001)], [(1, 'A')]) and not close([(1,)], [(1, 2)]) and close([(1, 9)], [(1,)])
    assert sql_of('x ```sql\nSELECT 1;\n``` y') == 'SELECT 1;' and sql_of('SELECT 2') == 'SELECT 2' and sql_of('```sql\nSELECT 3') == 'SELECT 3'
    assert run_sql('wren', 'DELETE FROM claims')[1] and run_sql('wren', 'WITH RECURSIVE a(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM a) SELECT COUNT(*) FROM a', 1)[1] == 'interrupted'
    print(run_sql('wren', 'DELETE FROM claims')); print(schema('wren', values=True)); print(schema('superhero', values=True, describe=True)[:1500])
    for w in ('new', 'old'):
        g = gold(w); print(w, len(g), 'errors', [(k, v['error']) for k, v in g.items() if v['error']], 'empty', sum(v['rows'] == [] for v in g.values()), 'slowest', sorted([(v['seconds'], k) for k, v in g.items()])[-6:], 'most rows', max(len(v['rows'] or []) for v in g.values()))
    a, b = gold('new'), gold('old'); print('same rows by both references', sum(same(a[k]['rows'], b[k]['rows']) for k in a))
