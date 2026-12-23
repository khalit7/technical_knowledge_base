"""Round 2 of the measurements, one part for each argument: mongo (what comes from the disk, what a checkpoint writes; 2 minutes), redis (writes a second; half a minute),
pg (long texts in an INCLUDE index, table pages of the newest 50; 1 minute), cass (a partition in three places, the later time wins; 1 minute), why (what stands behind six numbers: PostgreSQL, Redis's values, one MongoDB checkpoint write by write; 2 minutes). Results: l16.json, key 'more'."""
from common16 import *
import datetime, re, shutil, signal, subprocess
what = sys.argv[1]; D = W + '/run/more_' + what; R = {}; shutil.rmtree(D, ignore_errors=True); os.makedirs(D); med = lambda v: sorted(v)[len(v) // 2]
def keep(d):
    a = json.load(open(H + '/l16.json')).get('more', {}); a[what] = d; save('more', a)
if what == 'mongo':
    import bson; from pymongo import MongoClient
    P = 55426; free(P); p = c = None
    # one set-up for the lesson: a replica set of one. alone=True only for the last number, the log of a single server
    def start(alone=False, trace=False):      # trace: strace writes down every pwrite64, with the file, so that bytes count as they reach the file, packed
        global p, c, pid
        p = subprocess.Popen([*(['strace', '-f', '-y', '-e', 'trace=pwrite64', '-o', D + '_trace'] if trace else []), W + '/env/bin/mongod', '--port', str(P), '--bind_ip', '127.0.0.1', '--dbpath', D, *([] if alone else ['--replSet', 'rs0']), '--wiredTigerCacheSizeGB', '1', '--logpath', D + '/log', '--unixSocketPrefix', D], stdout=subprocess.DEVNULL); wait(P); c = MongoClient('127.0.0.1', P, directConnection=True); pid = c.admin.command('serverStatus')['pid']
        if not alone:
            try: c.admin.command('replSetInitiate', {'_id': 'rs0', 'members': [{'_id': 0, 'host': f'127.0.0.1:{P}'}]})
            except Exception: pass
            while not c.admin.command('hello').get('isWritablePrimary'): time.sleep(.1)
        return c.chat
    def stop(): c.close(); os.kill(pid, signal.SIGTERM); p.wait(90)
    db = start()
    try:
        rows = sample(); by = {}
        for r in rows: by.setdefault(r[1], []).append({'id': r[0], 'sender': r[3], 'body': r[4], 'tokens': r[5], 'sent_at': r[6]})
        for v in by.values(): v.sort(key=lambda m: (m['sent_at'], m['id']))
        for i in range(0, len(rows), 20000): db.messages.insert_many([{'_id': r[0], 'chat_id': r[1], 'sender': r[3], 'body': r[4], 'tokens': r[5], 'sent_at': r[6]} for r in rows[i:i + 20000]])
        db.messages.create_index([('chat_id', 1), ('sent_at', 1), ('_id', 1)]); L = [{'_id': k, 'messages': v} for k, v in by.items()]
        for i in range(0, len(L), 5000): db.chats.insert_many(L[i:i + 5000])
        # our chat's messages over and over: 4,109 and 7,044 of them in one document
        for i, k in ((-1, 12), (-2, 7)): db.chats.insert_one({'_id': i, 'messages': by[CHAT] * k})
        # buckets: a new document after every 100 messages; a chat's buckets are stored in the order of their last message, among everybody else's
        B = sorted(({'chat_id': k, 'n': j // 100, 'messages': v[j:j + 100]} for k, v in by.items() for j in range(0, len(v), 100)), key=lambda d: d['messages'][-1]['id'])
        for i in range(0, len(B), 5000): db.buckets.insert_many(B[i:i + 5000])
        db.buckets.create_index([('chat_id', 1), ('n', 1)]); c.admin.command('fsync')
        st = lambda t: db.command('collStats', t)['wiredTiger']; cache = lambda t, k: st(t)['cache'][k]; long = sorted((k for k, v in by.items() if len(v) > 100), key=lambda k: -len(by[k]))[:10]; cold = []
        def buckets(ch):
            n = db.buckets.find_one({'chat_id': ch}, {'n': 1}, sort=[('n', -1)])['n']; out = []
            while len(out) < 50 and n >= 0: out += [m['id'] for m in db.buckets.find_one({'chat_id': ch, 'n': n})['messages'][::-1]]; n -= 1
            return out[:50]
        ask = {'messages': lambda ch: [m['_id'] for m in db.messages.find({'chat_id': ch}).sort([('sent_at', -1), ('_id', -1)]).limit(50)], 'chats': lambda ch: [m['id'] for m in db.chats.find_one({'_id': ch}, {'messages': {'$slice': -50}})['messages']][::-1], 'buckets': buckets}
        R['tree'] = {t: [st(t)['btree']['maximum tree depth'], re.findall('leaf_page_max=[^,]*|memory_page_image_max=[^,]*|block_compressor=[^,]*', st(t)['creationString'])] for t in ask}; print(R['tree'])
        # The counter also counts inner pages of the collection's tree. So each document of the answer is fetched by itself: a step of 2 is an inner page and a piece with documents, a step of 1 a piece.
        kb = lambda t: (cache(t, 'pages read into cache'), cache(t, 'bytes read into cache'))
        def used(t, ch):      # the documents that the question reads
            if t == 'messages': return [m['id'] for m in by[ch][-50:]]
            if t == 'chats': return [ch]
            d = [(x['n'], len(x['messages']), x['_id']) for x in db.buckets.find({'chat_id': ch}).sort('n', -1)]; k = 1 if d[0][1] >= 50 else 2; return [x[2] for x in d[:k]]
        def one(t, ch):
            global db
            ids = used(t, ch); stop(); db = start(); a = kb(t); got = ask[t](ch); b = kb(t); assert ch < 0 or got == [m['id'] for m in by[ch][::-1][:50]]
            stop(); db = start(); step = []
            for i in ids: x = kb(t); db[t].find_one({'_id': i}); y = kb(t); step.append(y[0] - x[0])
            return {'pages, bytes': [b[0] - a[0], b[1] - a[1]], 'pieces with documents': sum(z > 0 for z in step), 'inner pages': sum(z - 1 for z in step if z > 0)}
        for ch in [CHAT] + [k for k in long if k != CHAT]:
            row = {'chat': ch, 'messages': len(by[ch]), **{t: one(t, ch) for t in ask}}; cold.append(row); print(row, flush=True)
        R['restarted before each question'] = cold; R['one long document'] = {n: one('chats', i) for n, i in ((587 * 12, -1), (587 * 7, -2))}; print(R['one long document'])
        # one message added, then a checkpoint: the log, and what the whole server writes to its files, packed
        now = datetime.datetime(2026, 7, 1); n = [3 * 10**7]; six = next(k for k, v in by.items() if len(v) == 6); size = lambda ch: len(bson.encode(db.chats.find_one({'_id': ch})))
        uri = lambda t: st(t)['uri'].split(':')[-1]
        def packed(t): return sum(int(x.rsplit('=', 1)[1]) for x in open(D + '_trace') if uri_[t] in x and re.search(r'= \d+$', x))
        def cnt(t): s = c.admin.command('serverStatus')['wiredTiger']; return s['log']['log bytes of payload data'], packed(t), cache(t, 'bytes written from cache')
        stop(); db = start(trace=True); uri_ = {t: uri(t) for t in ask}
        def cost(t, f, times=5):
            out = []
            for _ in range(times): c.admin.command('fsync'); a = cnt(t); f(); b = cnt(t); c.admin.command('fsync'); z = cnt(t); out.append({'log': b[0] - a[0], 'its file, packed': z[1] - a[1], 'this collection, unpacked': z[2] - a[2]})
            return out
        def m(): n[0] += 1; return {'sender': 'user', 'body': 'And brown rice?', 'tokens': 4, 'sent_at': now}
        push = lambda ch: lambda: db.chats.update_one({'_id': ch}, {'$push': {'messages': {'id': n[0], **m()}}})
        W2 = {'nothing': {'cost': cost('chats', lambda: None)}, 'its own document': {'cost': cost('messages', lambda: db.messages.insert_one({'_id': n[0] + 1, 'chat_id': CHAT, **m()}))}}
        for name, ch in (('chat of 6', six), ('chat of 587', CHAT), ('chat of 7,044', -1)): W2[name] = {'document': size(ch), 'cost': cost('chats', push(ch))}
        def hundred(): [push(-1)() for _ in range(100)]
        W2['chat of 7,044, 100 messages before the checkpoint'] = {'cost': cost('chats', hundred, 3)}
        stop(); db = start(alone=True, trace=True); W2['a single server, chat of 587'] = {'cost': cost('chats', push(CHAT), 3)}
        for k, v in W2.items(): print(k, v)
        R['one message, then a checkpoint'] = W2; keep(R)
    finally: stop(); shutil.rmtree(D, ignore_errors=True); os.path.exists(D + '_trace') and os.remove(D + '_trace')
if what == 'redis':
    import redis; P = 55446; free(P); BIN = os.path.expanduser('~/kb_data/db/env/bin/redis-server')
    for f in ('everysec', 'always'):
        v = []
        for k in range(3):
            shutil.rmtree(D, ignore_errors=True); os.makedirs(D); p = subprocess.Popen([BIN, '--port', str(P), '--bind', '127.0.0.1', '--dir', D, '--save', '', '--appendonly', 'yes', '--appendfsync', f, '--logfile', D + '/log'], stdout=subprocess.DEVNULL)
            try:
                wait(P); r = redis.Redis(host='127.0.0.1', port=P); r.ping(); n = 0; t = time.perf_counter()
                while time.perf_counter() - t < 3: r.rpush('chat:1', 'And brown rice?'); n += 1
                v.append(round(n / 3))
            finally: p.send_signal(signal.SIGTERM); p.wait(60)
        R[f] = {'writes a second, one client': v, 'middle': med(v)}
    keep(R); shutil.rmtree(D, ignore_errors=True)
if what == 'pg':
    sys.path.insert(0, WORLD); from dbw import World
    w = World('pg_big', 55416, '~/kb_data/db/lessons/l16')
    try:
        Q = f'SELECT ctid FROM messages WHERE chat_id = {CHAT} ORDER BY sent_at DESC, id DESC LIMIT 50'
        # long texts: the first characters of this lesson's own text, as real English prose
        import html; s = ' '.join(open(f'{H}/../parts/20_read_{k}.html').read() for k in 'cd'); s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<pre.*?</pre>|<[^>]+>', ' ', s, flags=re.S))).replace("'", "''")
        w.run('CREATE TABLE few AS SELECT * FROM messages LIMIT 1000; CREATE INDEX by_chat_all ON few (chat_id, sent_at, id) INCLUDE (sender, body)'); T = {}
        for n in range(3000, 8001, 500): x = w.record(f"INSERT INTO few (id, chat_id, sender, body, sent_at) VALUES (1, 1, 'assistant', left('{s[:9000]}', {n}), '2026-07-01')")[0]; T[n] = x.get('error') or 'stored'
        R['prose in the INCLUDE index'] = T; w.run('CREATE INDEX by_chat_time ON messages (chat_id, sent_at, id)'); w.run("SET maintenance_work_mem = '1GB'"); w.run('CLUSTER messages USING by_chat_time')
        w.run(f"""INSERT INTO messages (id, chat_id, reply_to, sender, body, tokens, sent_at) SELECT 20000000 + g, CASE WHEN g % 400 = 0 THEN {CHAT} ELSE 1 + (g * 7919) % 1000000 END, NULL, 'user', 'One more question about this, please.', 9, timestamp '2026-07-01' + g * interval '1 minute' FROM generate_series(1, 20000) g WHERE EXISTS (SELECT 1 FROM chats WHERE chats.id = CASE WHEN g % 400 = 0 THEN {CHAT} ELSE 1 + (g * 7919) % 1000000 END)""")
        w.run('VACUUM ANALYZE messages'); R['20,000 new messages'] = {'table pages with the newest 50': len(w.pages_of(Q)), 'pages': w.count(Q.replace('ctid', 'id, sender, body, sent_at'))['pages']}; keep(R)
    finally: w.remove()
if what == 'cass':
    src = open(H + '/measure_cass.py').read(); src = src[src.index('C = W +'):src.index('    def refused(')].replace("D = W + '/run/cass'", "D = W + '/run/more_cass'").replace("R['version']", "R['version']"); src += '''
    s.execute('DROP TABLE IF EXISTS messages_by_chat'); s.execute(open(H + '/messages_by_chat.cql').read().rstrip().rstrip(';'))
    ins = "INSERT INTO messages_by_chat (chat_id, sent_at, id, sender, body, user_id) VALUES (1, '%s', %d, 'user', '%s', 1)"; M = [m for m in json.load(open(SMALL))['messages']['rows'] if m[1] == 1]
    for m in M:
        s.execute(ins % (m[6], m[0], m[4]))
        if m[0] in (2, 4): nodetool('flush', 'chat')
    q = 'SELECT id FROM messages_by_chat WHERE chat_id = 1 LIMIT 2'
    def tr(): r = s.execute(q, trace=True); ids = [x[0] for x in r]; return ids, [e.description for e in r.get_query_trace(max_wait_sec=20).events]
    from cassandra import ConsistencyLevel; R['asked for a quorum'] = [x[0] for x in s.execute(SimpleStatement(q, consistency_level=ConsistencyLevel.QUORUM))]
    R['1 and 2 in one file, 4 in another, 6 in memory'] = tr(); nodetool('flush', 'chat'); nodetool('compact', 'chat'); R['after they were merged'] = tr()
    s.execute("INSERT INTO messages_by_chat (chat_id, sent_at, id, body) VALUES (5, '2026-03-03 11:00:00', 11, 'later') USING TIMESTAMP 200"); s.execute("INSERT INTO messages_by_chat (chat_id, sent_at, id, body) VALUES (5, '2026-03-03 11:00:00', 11, 'earlier') USING TIMESTAMP 100")
    R['the write with the earlier time sent last'] = [list(x) for x in s.execute('SELECT id, body FROM messages_by_chat WHERE chat_id = 5')]; d = s.execute('DESCRIBE TABLE messages_by_chat').one().create_statement; R['compression'] = re.search("compression = .*", d)[0]
    from cassandra import ConsistencyLevel; R['default level of the Python driver'] = ConsistencyLevel.value_to_name[cl.profile_manager.default.consistency_level]
    cl.shutdown(); keep(R)
finally:
    p.send_signal(signal.SIGTERM); p.wait(90); shutil.rmtree(D, ignore_errors=True)
'''
    exec(src)
if what == 'why':
    import bson; from pymongo import MongoClient; sys.path.insert(0, WORLD); from dbw import World
    w = World('pg_big', 55416, '~/kb_data/db/lessons/l16')
    try:
        w.run('CREATE INDEX by_chat ON messages (chat_id)'); R['index on chat_id'] = {'tree': w.btree('by_chat'), 'pages, chat of 587': w.count(f'SELECT id, sender, body, sent_at FROM messages WHERE chat_id = {CHAT} ORDER BY sent_at DESC, id DESC LIMIT 50')['pages'], 'pages, chat 500025 of 24': [w.count('SELECT id FROM messages WHERE chat_id = 500025')['pages'], len(w.pages_of('SELECT ctid FROM messages WHERE chat_id = 500025'))]}
        R['chats'] = {'all': w.one('SELECT COUNT(*) FROM chats'), 'with messages': w.one('SELECT COUNT(DISTINCT chat_id) FROM messages'), 'every tenth': w.one('SELECT COUNT(*) FROM chats WHERE id % 10 = 7'), 'every tenth, with messages': w.one('SELECT COUNT(DISTINCT chat_id) FROM messages WHERE chat_id % 10 = 7')}
    finally: w.remove()
    rows = sample(); ours = sorted((r for r in rows if r[1] == CHAT), key=lambda r: (r[6], r[0]))[-50:]; v = [json.dumps({'id': r[0], 'sender': r[3], 'body': r[4], 'tokens': r[5], 'sent_at': r[6].isoformat()}, separators=(',', ':'), ensure_ascii=False) for r in ours]
    now = datetime.datetime(2026, 7, 1); own = lambda r: len(bson.encode({'_id': r[0], 'chat_id': r[1], 'sender': r[3], 'body': r[4], 'tokens': r[5], 'sent_at': r[6]}))
    R['the 50 as Redis keeps them'] = {'bytes': sum(len(x.encode()) for x in v), 'texts': sum(len(r[4].encode()) for r in ours), 'first': v[0]}; R['documents'] = {'the new message': own((3 * 10**7, CHAT, None, 'user', 'And brown rice?', 4, now)), 'average of the 50': sum(map(own, ours)) / 50}
    P = 55426; free(P); p = c = None
    def start(trace):
        global p, c, pid
        p = subprocess.Popen([*(['strace', '-f', '-y', '-e', 'trace=pwrite64', '-o', D + '_trace'] if trace else []), W + '/env/bin/mongod', '--port', str(P), '--bind_ip', '127.0.0.1', '--dbpath', D, '--replSet', 'rs0', '--wiredTigerCacheSizeGB', '1', '--logpath', D + '/log', '--unixSocketPrefix', D], stdout=subprocess.DEVNULL); wait(P); c = MongoClient('127.0.0.1', P, directConnection=True); pid = c.admin.command('serverStatus')['pid']
        try: c.admin.command('replSetInitiate', {'_id': 'rs0', 'members': [{'_id': 0, 'host': f'127.0.0.1:{P}'}]})
        except Exception: pass
        while not c.admin.command('hello').get('isWritablePrimary'): time.sleep(.1)
        return c.chat
    def stop(): c.close(); os.kill(pid, signal.SIGTERM); p.wait(90)
    db = start(False)
    try:
        for i in range(0, len(rows), 20000): db.messages.insert_many([{'_id': r[0], 'chat_id': r[1], 'sender': r[3], 'body': r[4], 'tokens': r[5], 'sent_at': r[6]} for r in rows[i:i + 20000]])
        stop(); db = start(True); u = db.command('collStats', 'messages')['wiredTiger']['uri'].split(':')[-1]; out = []      # after a restart, as in the part mongo: without it the newest messages are still one large page in memory, and a checkpoint writes about 580,000 bytes
        for k in range(3):
            c.admin.command('fsync'); time.sleep(.3); n = len(open(D + '_trace').readlines()); db.messages.insert_one({'_id': 3 * 10**7 + k, 'chat_id': CHAT, 'sender': 'user', 'body': 'And brown rice?', 'tokens': 4, 'sent_at': now}); c.admin.command('fsync'); time.sleep(.3)
            out.append([int(x.rsplit('=', 1)[1]) for x in open(D + '_trace').readlines()[n:] if u in x and re.search(r'= \d+$', x)])
        R['one checkpoint, write by write'] = out; keep(R)
    finally: stop(); shutil.rmtree(D, ignore_errors=True); os.path.exists(D + '_trace') and os.remove(D + '_trace')
