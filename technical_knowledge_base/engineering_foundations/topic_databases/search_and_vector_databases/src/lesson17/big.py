"""The 10 million messages: pages with and without a word index, and what the index costs. Writes l17.json, part 'big'. Only counts: the texts are made from patterns and say nothing about the quality of a search."""
from common17 import *
R = {}; W = "to_tsvector('english', body)"
with World('pg_big', PORT, FOLDER + 'b') as w:
    one = lambda c: w.one(f'SELECT COUNT(*) FROM messages WHERE {c}')
    R['counts'] = {k: one(c) for k, c in {'refund': "body ILIKE '%refund%'", 'money back, no refund': "body ILIKE '%money back%' AND body NOT ILIKE '%refund%'", 'refund LIKE': "body LIKE '%refund%'"}.items()}
    R['table'] = w.size('messages'); Q = "SELECT id, body FROM messages WHERE body ILIKE '%refund%'"; R['ilike'] = plan(w, Q); R['ilike pages'] = w.count(Q)['pages']
    w.run("SET maintenance_work_mem = '1GB'"); t = time.time(); w.run(f"CREATE INDEX messages_words ON messages USING gin ({W})"); R['gin build s'] = round(time.time() - t, 1); w.run('ANALYZE messages')
    R['gin'] = w.size('messages_words'); F = lambda q: f"SELECT id, body FROM messages\nWHERE {W} @@ {q}"
    R['words'] = plan(w, F("to_tsquery('english', 'refund')")); R['words count'] = w.count(F("to_tsquery('english', 'refund')"))
    R['money & back'] = one(f"{W} @@ to_tsquery('english', 'money & back')"); R['money <-> back'] = one(f"{W} @@ phraseto_tsquery('english', 'money back')")
    R['money and back apart'] = w.rows(f"SELECT body, COUNT(*) FROM messages WHERE {W} @@ to_tsquery('english', 'money & back') AND body NOT ILIKE '%money back%' GROUP BY body ORDER BY 2 DESC, 1 LIMIT 4")
    R['phrase plan'] = plan(w, F("phraseto_tsquery('english', 'money back')"))
    R['both'] = w.count(F("websearch_to_tsquery('english', 'refund or \"money back\"')")); R['entries per message'] = float(w.one(f'SELECT AVG(LENGTH({W})) FROM messages WHERE id <= 1000000'))
    # the price: 1,000 new messages, copies of 1,000 old ones, with their other indexes unchanged; each case starts after a checkpoint and is taken back
    INS = "INSERT INTO messages (id, chat_id, reply_to, sender, body, tokens, sent_at) SELECT id + 20000000, chat_id, NULL, sender, body, tokens, sent_at FROM messages WHERE id BETWEEN 5000001 AND 5001000"
    def ins(label):
        w.run('CHECKPOINT'); w.run('BEGIN'); p = w.rows('EXPLAIN (ANALYZE, BUFFERS, WAL, TIMING OFF, FORMAT JSON) ' + INS)[0][0][0]['Plan']; w.run('ROLLBACK')
        return {'dirtied': p['Shared Dirtied Blocks'], 'wal records': p['WAL Records'], 'wal bytes': p['WAL Bytes'], 'full pages': p['WAL FPI']}
    R['new entries'] = int(w.one(f'SELECT SUM(LENGTH({W})) FROM messages WHERE id BETWEEN 5000001 AND 5001000'))
    R['insert'] = {}; R['insert']['gin, pending list'] = ins(''); w.run('ALTER INDEX messages_words SET (fastupdate = off)'); w.run("SELECT gin_clean_pending_list('messages_words')"); w.run('VACUUM messages'); R['insert']['gin, at once'] = ins('')
    w.run('DROP INDEX messages_words'); w.run('VACUUM messages'); R['insert']['no word index'] = ins('')
    w.run('CREATE EXTENSION pg_trgm'); t = time.time(); w.run('CREATE INDEX messages_pieces ON messages USING gin (body gin_trgm_ops)'); R['trgm build s'] = round(time.time() - t, 1); w.run('ANALYZE messages'); R['trgm'] = w.size('messages_pieces'); R['trgm plan'] = plan(w, Q); R['trgm count'] = w.count(Q)
w.remove(); save('big', R); print(json.dumps(R, indent=1, ensure_ascii=False).replace('\\n', '\n'))
