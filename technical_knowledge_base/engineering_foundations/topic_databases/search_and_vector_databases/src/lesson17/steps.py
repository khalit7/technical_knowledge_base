"""Round 1. On the six messages, the printed statements themselves: step 1 and step 2 of hybrid.sql alone, the whole statement, the same for "error or E4012", the deleted message, and what the server says to one index on two columns. Writes l17.json, part 'steps'."""
from common17 import *
D = json.load(open(DATA + 'small.json')); R = {}; HY = open(HERE + '/hybrid.sql').read()
with World('blank', PORT, FOLDER + 's', more=MORE) as w:
    w.run('CREATE EXTENSION vector'); w.run('CREATE TABLE inbox (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, body TEXT NOT NULL, embedding vector(384))')
    for i, u, b, e in D['messages']: w.rows('INSERT INTO inbox VALUES (%s, %s, %s, %s) RETURNING id', [i, u, b, vec(e)])
    P = lambda q: w.psql(q).rstrip('\n'); fill = lambda q, s, v='error E4012': q.replace('$1', f"'{s}'").replace('$2', f"'{vec(D['searches'][v])}'")
    one = HY[HY.index('  SELECT id, ROW'):HY.index('), nearest')]; two = 'WITH ' + HY[HY.index('nearest AS'):HY.index('SELECT id,              --')]
    R['words'] = P(fill(one, 'error E4012') + ';'); R['meaning'] = P(fill(two, '') + 'SELECT * FROM by_meaning ORDER BY place;')
    R['all'] = P(fill(HY, 'error E4012')); R['refund'] = P(fill(HY, 'refund', 'refund')); R['or'] = P(fill(HY, 'error or E4012')); R['places, or'] = P(fill(one, 'error or E4012') + ';')
    R['rank'] = P("SELECT id, round(ts_rank(to_tsvector('english', body), query)::numeric, 4) AS rank, body\nFROM inbox, to_tsquery('english', 'money | error') AS query\nWHERE to_tsvector('english', body) @@ query ORDER BY rank DESC, id;")
    a, b = w.connect(), w.connect(); Q = fill(HY, 'error E4012').rstrip().rstrip(';'); ids = lambda: [r[0] for r in b.execute(Q).fetchall()][:3]
    s = [['before', ids()]]; a.execute('BEGIN'); a.execute('DELETE FROM inbox WHERE id = 10'); s.append(['deleted, not committed', ids()]); a.execute('COMMIT'); s.append(['committed', ids()]); R['delete, first three'] = s; a.close(); b.close()
    try: w.run('CREATE INDEX ON inbox USING hnsw (user_id, embedding vector_cosine_ops)')
    except Exception as e: R['two columns'] = str(e).split('\n')[0]
    R['largest distance'] = w.one("SELECT '[1,0]'::vector <=> '[-1,0]'::vector")
w.remove(); save('steps', R)
for k, v in R.items(): print('==', k); print(v)
