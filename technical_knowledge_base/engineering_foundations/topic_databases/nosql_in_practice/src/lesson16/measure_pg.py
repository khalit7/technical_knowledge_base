"""PostgreSQL 18.7, all 10 million messages: the latest 50 messages of one long chat in six layouts, and what one new message writes. About 4 minutes."""
from common16 import *; sys.path.insert(0, WORLD)
from dbw import World
Q = f"SELECT id, sender, body, sent_at FROM messages WHERE chat_id = {CHAT} ORDER BY sent_at DESC, id DESC LIMIT 50"
w = World('pg_big', 55416, '~/kb_data/db/lessons/l16'); R = {}
def lay(name, q=Q, **k):
    c = w.count(q); R[name] = {'pages': c['pages'], 'nodes': c['nodes'], 'removed': c['removed by filter'], 'heap fetches': c['heap fetches'], 'plan': w.explain(q), 'ms': sorted(w.rows('EXPLAIN (ANALYZE, BUFFERS OFF, FORMAT JSON) ' + q)[0][0][0]['Execution Time'] for _ in range(5 if c['pages'] > 1e5 else 21))[2 if c['pages'] > 1e5 else 10], **k}; print(name, c['pages'], c['nodes'], flush=True)
try:
    ids = [r[0] for r in w.rows(Q)]; pages50 = w.pages_of(f"SELECT ctid FROM messages WHERE chat_id = {CHAT} ORDER BY sent_at DESC, id DESC LIMIT 50"); pagesall = w.pages_of(f"SELECT ctid FROM messages WHERE chat_id = {CHAT}")
    R['chat'] = {'messages': w.one(f'SELECT COUNT(*) FROM messages WHERE chat_id = {CHAT}'), 'table pages with the 50': len(pages50), 'table pages with all': len(pagesall), 'latest 50 ids': ids, 'first day, last day': w.rows(f'SELECT min(sent_at), max(sent_at) FROM messages WHERE chat_id = {CHAT}')[0],
                 'bytes of the 50 bodies': w.one(f"SELECT SUM(octet_length(body)) FROM ({Q}) t"), 'chats with more than 50 messages': w.one('SELECT COUNT(*) FROM (SELECT 1 FROM messages GROUP BY chat_id HAVING COUNT(*) > 50) t')}
    lay('no index')
    w.run('CREATE INDEX by_chat ON messages (chat_id)'); lay('index chat_id', size=w.size('by_chat')); w.run('DROP INDEX by_chat')
    w.run('CREATE INDEX by_chat_time ON messages (chat_id, sent_at, id)'); lay('index chat_id, sent_at, id', size=w.size('by_chat_time'), tree=w.btree('by_chat_time'))
    # the other 24-message chat of lesson 4, for comparison
    lay('index chat_id, sent_at, id: chat 500025', Q.replace(str(CHAT), '500025'))
    # the second question: every message of one user, over all his chats
    w.run('CREATE INDEX chats_user ON chats (user_id)'); U = f"SELECT messages.id, body FROM chats JOIN messages ON messages.chat_id = chats.id WHERE user_id = {OWNER} ORDER BY messages.sent_at DESC, messages.id DESC LIMIT 50"
    lay('owner: latest 50 over all chats', U, chats=w.one(f'SELECT COUNT(*) FROM chats WHERE user_id = {OWNER}'), messages=w.one(f'SELECT COUNT(*) FROM chats JOIN messages ON messages.chat_id = chats.id WHERE user_id = {OWNER}'))
    w.run('CREATE INDEX by_chat_all ON messages (chat_id, sent_at, id) INCLUDE (sender, body)'); lay('index with INCLUDE', size=w.size('by_chat_all'), tree=w.btree('by_chat_all'))
    big = w.record(f"INSERT INTO messages (id, chat_id, reply_to, sender, body, tokens, sent_at) VALUES (20000001, {CHAT}, NULL, 'assistant', (SELECT string_agg(md5(g::text), '') FROM generate_series(1, 200) g), 1500, '2026-07-01')")[0]; R['long body, INCLUDE'] = big
    w.run('DROP INDEX by_chat_all')
    # one JSON document for each chat
    w.run("SET work_mem = '512MB'"); w.run("""CREATE TABLE chat_docs (chat_id INTEGER PRIMARY KEY, doc JSONB NOT NULL);
INSERT INTO chat_docs SELECT chat_id, jsonb_build_object('messages', jsonb_agg(jsonb_build_object('id', id, 'sender', sender, 'body', body, 'tokens', tokens, 'sent_at', sent_at) ORDER BY sent_at, id)) FROM messages GROUP BY chat_id;"""); w.run('VACUUM ANALYZE chat_docs'); w.run('RESET work_mem')
    J = f"SELECT jsonb_path_query_array(doc, '$.messages[last - 49 to last]') FROM chat_docs WHERE chat_id = {CHAT}"
    assert [m['id'] for m in w.one(J)][::-1] == ids
    lay('one document', J, stored=w.one(f'SELECT pg_column_size(doc) FROM chat_docs WHERE chat_id = {CHAT}'), raw=w.one(f'SELECT octet_length(doc::text) FROM chat_docs WHERE chat_id = {CHAT}'), table=w.one("SELECT pg_table_size('chat_docs')"),
        whole=w.one(f"SELECT 1") and [r[0] for r in w.rows(f'EXPLAIN (ANALYZE, SERIALIZE, TIMING OFF, SUMMARY OFF) SELECT doc FROM chat_docs WHERE chat_id = {CHAT}')])
    # what one new message writes: log bytes of the statement, second time (the first change of a page after a checkpoint copies the page: lesson 7)
    small = w.one("SELECT chat_id FROM chat_docs WHERE jsonb_array_length(doc->'messages') = 6 ORDER BY chat_id LIMIT 1"); A = {}
    def wal(sql): return w.rows('EXPLAIN (ANALYZE, WAL, BUFFERS OFF, FORMAT JSON) ' + sql)[0][0][0]['Plan']
    n = [30000000]
    def ins(chat): n[0] += 1; return f"INSERT INTO messages (id, chat_id, reply_to, sender, body, tokens, sent_at) VALUES ({n[0]}, {chat}, NULL, 'user', 'And brown rice?', 4, '2026-07-01')"
    def app(chat): n[0] += 1; return f"""UPDATE chat_docs SET doc = jsonb_insert(doc, '{{messages,-1}}', '{{"id": {n[0]}, "sender": "user", "body": "And brown rice?", "tokens": 4, "sent_at": "2026-07-01T00:00:00"}}', true) WHERE chat_id = {chat}"""
    for name, f, c in (('row', ins, CHAT), ('long document', app, CHAT), ('document of 6 messages', app, small)):
        v = [wal(f(c)) for _ in range(6)]; A[name] = {'log bytes': [x.get('WAL Bytes') for x in v], 'copies': [x.get('WAL FPI', 0) for x in v]}
    R['one new message'] = A; w.run('DELETE FROM messages WHERE id > 20000000'); w.run('VACUUM messages'); w.run('VACUUM FULL chat_docs'); print(A)
    # rules that the server keeps
    R['rules'] = w.record(f"INSERT INTO messages (id, chat_id, reply_to, sender, body, tokens, sent_at) VALUES (20000001, 99999999, NULL, 'user', 'hello', 1, '2026-07-01'); INSERT INTO messages (id, chat_id, reply_to, sender, body, tokens, sent_at) VALUES (1, 5, NULL, 'user', 'hello', 1, '2026-07-01')")
    # sorted once by CLUSTER, then new messages arrive in between
    w.run("SET maintenance_work_mem = '1GB'"); t = time.time(); w.run('CLUSTER messages USING by_chat_time'); w.run('VACUUM ANALYZE messages'); lay('after CLUSTER', seconds=round(time.time() - t), size=w.size('messages'))
    w.run(f"""INSERT INTO messages (id, chat_id, reply_to, sender, body, tokens, sent_at) SELECT 20000000 + g, CASE WHEN g % 400 = 0 THEN {CHAT} ELSE 1 + (g * 7919) % 1000000 END, NULL, 'user', 'One more question about this, please.', 9, timestamp '2026-07-01' + g * interval '1 minute' FROM generate_series(1, 20000) g WHERE EXISTS (SELECT 1 FROM chats WHERE chats.id = CASE WHEN g % 400 = 0 THEN {CHAT} ELSE 1 + (g * 7919) % 1000000 END)""")
    w.run('VACUUM messages'); lay('after CLUSTER and 20,000 new messages, 50 of them here')
    # the same sample that the other engines get
    w.run(f"CREATE TABLE tenth AS SELECT * FROM messages WHERE {SAMPLE} AND id <= 10000420 ORDER BY id"); w.run('CREATE INDEX tenth_i ON tenth (chat_id, sent_at, id)'); w.run('VACUUM ANALYZE tenth'); lay('sample: index', Q.replace('FROM messages', 'FROM tenth'), size=w.size('tenth'))
    w.run("CREATE TABLE agent_runs (id INTEGER PRIMARY KEY, state JSONB NOT NULL); INSERT INTO agent_runs SELECT g, jsonb_build_object('step', g % 9, 'status', CASE WHEN g % 1000 = 0 THEN 'waiting' ELSE 'done' END, 'tools', jsonb_build_array('search', 'run_' || g % 50)) FROM generate_series(1, 100000) g"); w.run('VACUUM ANALYZE agent_runs')
    G = {}; q1, q2 = "SELECT id FROM agent_runs WHERE state->>'status' = 'waiting'", "SELECT id FROM agent_runs WHERE state @> '{\"status\": \"waiting\"}'"
    G['no index'] = [w.count(q)['pages'] for q in (q1, q2)]; w.run("CREATE INDEX runs_status ON agent_runs ((state->>'status')); CREATE INDEX runs_gin ON agent_runs USING gin (state)"); w.run('ANALYZE agent_runs')
    for n, q in (('expression index', q1), ('GIN', q2)): c = w.count(q); G[n] = [c['rows'], c['pages'], c['nodes']]
    G['sizes'] = [w.size('runs_status')['bytes'], w.size('runs_gin')['bytes']]; R['agent state'] = G
    save('pg', R)
finally: w.remove()
