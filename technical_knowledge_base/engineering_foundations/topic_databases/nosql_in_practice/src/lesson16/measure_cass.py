"""Cassandra 5.0.9, one node, 2 GB of heap: the sample of 1,005,496 messages in a table made for "the latest 50 messages of a chat", what it refuses, and two writes with a kill in between. About 4 minutes."""
from common16 import *
import re, shutil, signal, subprocess
C = W + '/cass/apache-cassandra-5.0.9'; D = W + '/run/cass'; CQL, STO, SSL, JMX = 55436, 55437, 55438, 55439
for x in (CQL, STO, SSL, JMX): free(x)
KEEP = 'keep' in sys.argv and os.path.exists(D)
if not KEEP: shutil.rmtree(D, ignore_errors=True)
os.makedirs(D + '/conf', exist_ok=True); shutil.copytree(C + '/conf', D + '/conf', dirs_exist_ok=True)
y = open(C + '/conf/cassandra.yaml').read()
for a, b in ((r'^native_transport_port: .*', f'native_transport_port: {CQL}'), (r'^storage_port: .*', f'storage_port: {STO}'), (r'^ssl_storage_port: .*', f'ssl_storage_port: {SSL}'), (r'^listen_address: .*', 'listen_address: 127.0.0.1'), (r'^rpc_address: .*', 'rpc_address: 127.0.0.1')): y = re.sub(a, b, y, flags=re.M)
y = y.replace('127.0.0.1:7000', f'127.0.0.1:{STO}') + f'\ndata_file_directories: [{D}/data]\ncommitlog_directory: {D}/commitlog\nsaved_caches_directory: {D}/saved_caches\nhints_directory: {D}/hints\ncdc_raw_directory: {D}/cdc_raw\n'
if 'ssl_storage_port' not in y: y += f'ssl_storage_port: {SSL}\n'
open(D + '/conf/cassandra.yaml', 'w').write(y)
e = open(C + '/conf/cassandra-env.sh').read(); open(D + '/conf/cassandra-env.sh', 'w').write(re.sub(r'^JMX_PORT=.*', f'JMX_PORT="{JMX}"', e, flags=re.M))
env = dict(os.environ, JAVA_HOME=W + '/env/lib/jvm', CASSANDRA_CONF=D + '/conf', CASSANDRA_LOG_DIR=D + '/logs', MAX_HEAP_SIZE='2G', HEAP_NEWSIZE='400M')
p = subprocess.Popen([C + '/bin/cassandra', '-f'], stdout=open(D + '/out', 'w'), stderr=subprocess.STDOUT, env=env)
def nodetool(*a): r = subprocess.run([C + '/bin/nodetool', '-h', '127.0.0.1', '-p', str(JMX), *a], capture_output=True, text=True, env=env); return r.stdout + r.stderr
R = {}
try:
    wait(CQL, 240)
    from cassandra.cluster import Cluster
    from cassandra.concurrent import execute_concurrent_with_args
    from cassandra.query import SimpleStatement
    for _ in range(30):
        try: cl = Cluster(['127.0.0.1'], port=CQL); s = cl.connect(); break
        except Exception as x: time.sleep(1); last = x
    s.default_timeout = 120; R['version'] = s.execute('SELECT release_version FROM system.local').one()[0]
    s.execute("CREATE KEYSPACE IF NOT EXISTS chat WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1}"); s.set_keyspace('chat')
    def refused(q, a=None):
        try: r = list(s.execute(q, a)); return {'query': q, 'rows': len(r)}
        except Exception as x: return {'query': q, 'error': str(getattr(x, 'message', x))}
    if not KEEP:
        s.execute('CREATE TABLE messages_by_chat (chat_id int, sent_at timestamp, id int, sender text, body text, tokens int, user_id int, PRIMARY KEY ((chat_id), sent_at, id)) WITH CLUSTERING ORDER BY (sent_at DESC, id DESC)')
        ins = s.prepare('INSERT INTO messages_by_chat (chat_id, sent_at, id, sender, body, tokens, user_id) VALUES (?, ?, ?, ?, ?, ?, ?)'); rows = sample(); t = time.time()
        todo = [(r[1], r[6], r[0], r[3], r[4], r[5], r[7]) for r in rows]
        for i in range(0, len(todo), 50000):
            for ok, x in execute_concurrent_with_args(s, ins, todo[i:i + 50000], concurrency=64, raise_on_first_error=True): pass
        R['load'] = {'messages': len(rows), 'seconds': round(time.time() - t)}; print(R['load'], flush=True); print(nodetool('flush', 'chat'))
        R['files after the load'] = [x for x in nodetool('tablestats', 'chat.messages_by_chat').split('\n') if re.search('SSTable count|Space used .live|Number of partitions|Compression ratio|Compacted partition maximum', x)]
        nodetool('compact', 'chat'); R['files after compaction'] = [x.strip() for x in nodetool('tablestats', 'chat.messages_by_chat').split('\n') if re.search('SSTable count|Space used .live|Number of partitions|Compacted partition maximum', x)]
    Q = f'SELECT id, sender, body, sent_at FROM messages_by_chat WHERE chat_id = {CHAT} LIMIT 50'
    def trace(q):
        r = s.execute(SimpleStatement(q, fetch_size=None), trace=True); got = list(r); tr = r.get_query_trace(max_wait_sec=20); return got, [re.sub(r'\[?/?127\.0\.0\.1:?\d*\]?', 'node', ev.description) for ev in tr.events]
    got, ev = trace(Q); assert [r.id for r in got] == json.load(open(H + '/l16.json'))['pg']['chat']['latest 50 ids']
    R['latest 50'] = {'query': Q, 'rows': len(got), 'trace': ev}
    R['refused'] = [refused(f'SELECT id, body FROM messages_by_chat WHERE user_id = {OWNER}')]
    got, ev = trace(f'SELECT id, body FROM messages_by_chat WHERE user_id = {OWNER} ALLOW FILTERING'); R['filtering'] = {'rows': len(got), 'trace': [x for x in ev if 'live rows' in x or 'Read' in x or 'anged' in x or 'range' in x][:12], 'live rows read': sum(int(m) for x in ev for m in re.findall(r'Read (\d+) live rows', x))}
    # a secondary index of Cassandra 5 (storage-attached)
    s.execute("CREATE INDEX IF NOT EXISTS by_user_sai ON messages_by_chat (user_id) USING 'sai'"); time.sleep(20)
    for _ in range(60):
        try: r, ev = trace(f'SELECT id, body FROM messages_by_chat WHERE user_id = {OWNER}'); R['with a secondary index'] = {'rows': len(r), 'trace': ev[-12:]}; break
        except Exception as x: R['with a secondary index'] = str(x); time.sleep(2)
    s.execute('DROP INDEX by_user_sai')
    save('cass', R)
    # by hand: the eight messages, two tables for two questions
    s.execute("CREATE KEYSPACE IF NOT EXISTS hand WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1}"); s.set_keyspace('hand')
    for t in ('messages_by_chat', 'messages_by_user', 'credits', 'users_by_email'): s.execute(f'DROP TABLE IF EXISTS {t}')
    for q in (open(H + '/messages_by_chat.cql').read() + open(H + '/messages_by_user.cql').read() + 'CREATE TABLE credits (user_id int PRIMARY KEY, balance int)').split(';'):
        if q.strip(): s.execute(q)
    j = json.load(open(SMALL)); owner = {c[0]: c[1] for c in j['chats']['rows']} if isinstance(j['chats'], dict) else {c['id']: c['user_id'] for c in j['chats']}
    M = j['messages']['rows'] if isinstance(j['messages'], dict) else [[m[k] for k in ('id', 'chat_id', 'reply_to', 'sender', 'body', 'tokens', 'sent_at')] for m in j['messages']]
    import datetime
    at = lambda x: datetime.datetime.fromisoformat(str(x)[:19]); both = ('INSERT INTO messages_by_chat (chat_id, sent_at, id, sender, body, user_id) VALUES (%s, %s, %s, %s, %s, %s)', 'INSERT INTO messages_by_user (user_id, sent_at, id, chat_id, body) VALUES (%s, %s, %s, %s, %s)')
    for m in M: s.execute(both[0], (m[1], at(m[6]), m[0], m[3], m[4], owner[m[1]])); s.execute(both[1], (owner[m[1]], at(m[6]), m[0], m[1], m[4]))
    show = lambda q: [list(r) for r in s.execute(q)]
    B = {'latest 2 of chat 1': show('SELECT id, body FROM messages_by_chat WHERE chat_id = 1 LIMIT 2'), 'every message of Emma': show('SELECT id, chat_id, body FROM messages_by_user WHERE user_id = 1'), 'refused': refused('SELECT id, body FROM messages_by_chat WHERE user_id = 1'),
         'since 3 March': show("SELECT id FROM messages_by_chat WHERE chat_id = 1 AND sent_at > '2026-03-03'"), 'refused, chat and id': refused('SELECT id FROM messages_by_chat WHERE chat_id = 1 AND id = 6'), 'refused order': refused('SELECT id FROM messages_by_chat WHERE id = 6'), 'token of each chat': show('SELECT DISTINCT chat_id, token(chat_id) FROM messages_by_chat')}
    # the program dies between the two writes
    code = f"import os,signal,datetime;from cassandra.cluster import Cluster;s=Cluster(['127.0.0.1'],port={CQL}).connect('hand')\ns.execute({both[0]!r},(1,datetime.datetime(2026,3,3,10,30),9,'user','And for four people?',1))\nos.kill(os.getpid(),signal.SIGKILL)"
    subprocess.run([sys.executable, '-c', code]); B['after the kill'] = {'chat 1': show('SELECT id FROM messages_by_chat WHERE chat_id = 1'), 'Emma': show('SELECT id FROM messages_by_user WHERE user_id = 1')}
    # a logged batch: both or none, in the end
    rs = s.execute("BEGIN BATCH INSERT INTO messages_by_chat (chat_id, sent_at, id, sender, body, user_id) VALUES (1, '2026-03-03 10:31:00', 10, 'user', 'And for five?', 1); INSERT INTO messages_by_user (user_id, sent_at, id, chat_id, body) VALUES (1, '2026-03-03 10:31:00', 10, 1, 'And for five?'); APPLY BATCH", trace=True); B['batch'] = [x.description for x in rs.get_query_trace(max_wait_sec=20).events]
    # rules: the same key again replaces the row; a chat that does not exist; a condition on one partition
    s.execute("INSERT INTO messages_by_chat (chat_id, sent_at, id, sender, body, user_id) VALUES (99, '2026-03-03 11:00:00', 11, 'user', 'hello', 1)"); s.execute("INSERT INTO messages_by_chat (chat_id, sent_at, id, sender, body, user_id) VALUES (99, '2026-03-03 11:00:00', 11, 'user', 'something else', 1)"); B['chat 99, the same key twice'] = show('SELECT id, body FROM messages_by_chat WHERE chat_id = 99')
    s.execute('INSERT INTO credits (user_id, balance) VALUES (2, 90)'); T = []
    for q in ('UPDATE credits SET balance = 40 WHERE user_id = 2 IF balance = 90', 'UPDATE credits SET balance = 60 WHERE user_id = 2 IF balance = 90'): r = s.execute(q, trace=True); T.append({'query': q, 'answer': [r2._asdict() for r2 in r], 'trace': [x.description for x in r.get_query_trace(max_wait_sec=20).events]})
    B['condition'] = T; r = s.execute('UPDATE credits SET balance = 41 WHERE user_id = 2', trace=True); B['plain update'] = [x.description for x in r.get_query_trace(max_wait_sec=20).events]
    save('cass', {'hand': B}); cl.shutdown()
finally:
    p.send_signal(signal.SIGTERM); p.wait(120)
    if 'keep' not in sys.argv: shutil.rmtree(D, ignore_errors=True)
