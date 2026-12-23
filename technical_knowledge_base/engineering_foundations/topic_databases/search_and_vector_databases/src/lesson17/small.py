"""The six messages: words, ranks, typing errors, distances, both together, and a message that is deleted. Writes l17.json, part 'small'."""
from common17 import *
D = json.load(open(DATA + 'small.json')); R = {}
with World('blank', PORT, FOLDER + 's', more=MORE) as w:
    w.run('CREATE EXTENSION vector; CREATE EXTENSION pg_trgm'); w.run('CREATE TABLE inbox (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, body TEXT NOT NULL)')
    w.run('INSERT INTO inbox (id, user_id, body) VALUES ' + ', '.join(f"({i}, {u}, '{b}')" for i, u, b, _ in D['messages']))
    P = lambda q: w.psql(q).rstrip('\n'); R['ilike'] = P("SELECT id, body FROM inbox WHERE body ILIKE '%refund%' ORDER BY id;")
    R['version'] = [w.one('SHOW server_version'), w.one("SELECT extversion FROM pg_extension WHERE extname = 'vector'")]
    R['tsvector'] = P("SELECT id, to_tsvector('english', body) AS words FROM inbox WHERE id IN (7, 8, 10) ORDER BY id;"); R['tsvector all'] = w.rows("SELECT id, to_tsvector('english', body)::text FROM inbox ORDER BY id")
    R['tsquery'] = P("SELECT to_tsquery('english', 'refunds') AS one, websearch_to_tsquery('english', 'error E4012') AS two;")
    R['web'] = P("""SELECT websearch_to_tsquery('english', '"money back" or refund -order') AS query;""")
    R['match'] = P("SELECT id, body FROM inbox\nWHERE to_tsvector('english', body) @@ to_tsquery('english', 'refunds') ORDER BY id;")
    R['entries'] = w.rows("SELECT word, array_agg(id ORDER BY id) FROM inbox, unnest(tsvector_to_array(to_tsvector('english', body))) AS word GROUP BY word ORDER BY word")
    R['rank'] = P("SELECT id, ts_rank(to_tsvector('english', body), query) AS rank, body\nFROM inbox, to_tsquery('english', 'money | error') AS query\nWHERE to_tsvector('english', body) @@ query ORDER BY rank DESC, id;")
    R['trgm'] = P("SELECT show_trgm('refund') AS refund, show_trgm('refudn') AS refudn, similarity('refund', 'refudn');"); R['trgm search'] = P("SELECT id, round(word_similarity('refudn', body)::numeric, 2) AS likeness, body FROM inbox ORDER BY likeness DESC, id LIMIT 3;")
    R['typo by words'] = w.one("SELECT COUNT(*) FROM inbox WHERE to_tsvector('english', body) @@ to_tsquery('english', 'refudn')")
    w.run('ALTER TABLE inbox ADD COLUMN embedding vector(384)')
    for i, u, b, e in D['messages']: w.rows('UPDATE inbox SET embedding = %s WHERE id = %s RETURNING id', [vec(e), i])
    dist = "SELECT id, round((embedding <=> '{v}')::numeric, 3) AS distance, body FROM inbox ORDER BY embedding <=> '{v}', id;"
    R['distance'] = {s: P(dist.format(v=vec(v))) for s, v in D['searches'].items()}
    HY = open(HERE + '/hybrid.sql').read()
    def hybrid(s, v, n=3):
        q = HY.replace('$1', f"'{s}'").replace('$2', f"'{v}'").replace('LIMIT 50', f'LIMIT {n}'); return q
    R['hybrid'] = {s: P(hybrid(s, vec(v))) for s, v in D['searches'].items()}
    R['by words'] = {s: P(f"SELECT id, ts_rank(to_tsvector('english', body), q) AS rank FROM inbox, websearch_to_tsquery('english', '{s}') q WHERE to_tsvector('english', body) @@ q ORDER BY rank DESC, id;") for s in D['searches']}
    # two sessions: request 1 deletes message 10 and has not finished; request 2 searches
    s = 'error E4012'; Q = hybrid(s, vec(D['searches'][s])).rstrip().rstrip(';'); a, b = w.connect(), w.connect(); ids = lambda: [r[0] for r in b.execute(Q).fetchall()]
    steps = [['before', ids()]]; a.execute('BEGIN'); a.execute('DELETE FROM inbox WHERE id = 10'); steps.append(['deleted, not committed', ids()]); a.execute('COMMIT'); steps.append(['committed', ids()]); R['delete'] = steps; a.close(); b.close()
w.remove(); save('small', R); print(json.dumps(R, indent=1, ensure_ascii=False).replace('\\n', '\n'))
