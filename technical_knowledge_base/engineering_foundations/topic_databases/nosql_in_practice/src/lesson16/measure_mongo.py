"""MongoDB 8.0.40, one server started as a replica set of one (transactions need that), the sample of 1,005,496 messages in two shapes: one document for each message, one for each chat.
About 2 minutes."""
from common16 import *
import datetime, shutil, signal, subprocess, pymongo, bson
from pymongo import MongoClient
P = 55426; D = W + '/run/mongo'; free(P); shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
p = subprocess.Popen([W + '/env/bin/mongod', '--port', str(P), '--bind_ip', '127.0.0.1', '--dbpath', D, '--replSet', 'rs0', '--wiredTigerCacheSizeGB', '1', '--logpath', D + '/log', '--unixSocketPrefix', D], stdout=subprocess.DEVNULL)
R = {}
try:
    wait(P); c = MongoClient('127.0.0.1', P, directConnection=True); c.admin.command('replSetInitiate', {'_id': 'rs0', 'members': [{'_id': 0, 'host': f'127.0.0.1:{P}'}]})
    while not c.admin.command('hello').get('isWritablePrimary'): time.sleep(.2)
    c.close(); c = MongoClient('127.0.0.1', P, directConnection=True); R['version'] = c.server_info()['version']; db = c.chat
    rows = sample(); R['messages'] = len(rows); by = {}
    # shape 1: a document for each message, in the order in which they were written
    for i in range(0, len(rows), 20000): db.messages.insert_many([{'_id': r[0], 'chat_id': r[1], 'sender': r[3], 'body': r[4], 'tokens': r[5], 'sent_at': r[6]} for r in rows[i:i + 20000]])
    db.messages.create_index([('chat_id', 1), ('sent_at', 1), ('_id', 1)])
    # shape 2: a document for each chat, with its messages inside
    for r in rows: by.setdefault(r[1], []).append({'id': r[0], 'sender': r[3], 'body': r[4], 'tokens': r[5], 'sent_at': r[6]})
    for v in by.values(): v.sort(key=lambda m: (m['sent_at'], m['id']))
    L = [{'_id': k, 'messages': v} for k, v in by.items()]; R['chats'] = len(L)
    for i in range(0, len(L), 5000): db.chats.insert_many(L[i:i + 5000])
    want = json.load(open(H + '/l16.json'))['pg']['chat']['latest 50 ids']
    f1 = db.messages.find({'chat_id': CHAT}).sort([('sent_at', -1), ('_id', -1)]).limit(50); f2 = db.chats.find({'_id': CHAT}, {'messages': {'$slice': -50}})
    a, b = list(f1.clone()), list(f2.clone())[0]; assert [m['_id'] for m in a] == want and [m['id'] for m in b['messages']][::-1] == want
    whole = len(bson.encode(db.chats.find_one({'_id': CHAT})))
    for k, f, got in (('a document for each message', f1, sum(len(bson.encode(m)) for m in a)), ('a document for each chat', f2, whole)):
        e = f.clone().explain()['executionStats']; R[k] = {'keysExamined': e['totalKeysExamined'], 'docsExamined': e['totalDocsExamined'], 'returned': e['nReturned'], 'bytes of the documents read': got}
    R['a document for each chat']['bytes sent back'] = len(bson.encode(b)); s = db.command('collStats', 'chats'); t = db.command('collStats', 'messages'); R['sizes'] = {'messages': [t['size'], t['storageSize'], t['totalIndexSize']], 'chats': [s['size'], s['storageSize'], s['totalIndexSize']]}
    # no index fits this question: every message of one sender in the shape 'a document for each chat'
    # one new message: what the server writes. fsync makes a checkpoint; the counters are WiredTiger's own
    def counters(): return {'journal': c.admin.command('serverStatus')['wiredTiger']['log']['log bytes of payload data'], 'files': sum(db.command('collStats', t)['wiredTiger']['cache']['bytes written from cache'] for t in ('messages', 'chats'))}
    def cost(f, n=5):
        out = []
        for _ in range(n):
            c.admin.command('fsync'); x = counters(); f(); y = counters(); c.admin.command('fsync'); z = counters(); out.append({'journal': y['journal'] - x['journal'], 'files': z['files'] - x['files']})
        return out
    k = [30000000]; now = datetime.datetime(2026, 7, 1)
    def m(): k[0] += 1; return {'sender': 'user', 'body': 'And brown rice?', 'tokens': 4, 'sent_at': now}
    six = next(d['_id'] for d in L if len(d['messages']) == 6)
    R['one new message'] = {'nothing': cost(lambda: None), 'its own document': cost(lambda: db.messages.insert_one({'_id': k[0] + 1, 'chat_id': CHAT, **m()})),
        'pushed into the chat of 587': cost(lambda: db.chats.update_one({'_id': CHAT}, {'$push': {'messages': {'id': k[0], **m()}}})), 'pushed into a chat of 6': cost(lambda: db.chats.update_one({'_id': six}, {'$push': {'messages': {'id': k[0], **m()}}}))}
    # the wall: messages of 1,000 characters pushed into one document until it is refused
    db.chats.insert_one({'_id': -1, 'messages': []}); n, step = 0, 1000; one = lambda i: {'id': i, 'sender': 'assistant', 'body': 'y' * 1000, 'tokens': 250, 'sent_at': now}
    while True:
        try: db.chats.update_one({'_id': -1}, {'$push': {'messages': {'$each': [one(n + j) for j in range(step)]}}}); n += step
        except pymongo.errors.PyMongoError as e:
            err = e
            if step == 1: break
            step //= 10
    R['wall'] = {'messages': n, 'bytes': len(bson.encode(db.chats.find_one({'_id': -1}))), 'bytes of one message': len(bson.encode(one(1))), 'error': str(err).split(', full error')[0], 'code': getattr(err, 'code', None), 'limit': c.admin.command('hello')['maxBsonObjectSize']}
    R['wall']['average bytes of one of our messages inside a chat'] = round(sum(len(bson.encode(x)) for x in by[CHAT]) / len(by[CHAT]))
    # rules: a message of a chat that does not exist
    r = db.messages.insert_one({'_id': 40000000, 'chat_id': 99999999, 'sender': 'user', 'body': 'hello'}); R['a message of a chat that does not exist'] = 'accepted' if r.acknowledged else 'refused'; 
    r = db.messages.insert_one({'_id': 40000001, 'chatid': CHAT, 'sender': 'user', 'body': 'a misspelt field'}); R['a misspelt field'] = 'accepted' if r.acknowledged else 'refused'
    # a transaction over two documents: killed in the middle, and one that finishes
    db.credits.insert_one({'_id': 2, 'balance': 90}); T = {}
    code = "import os,signal,sys;from pymongo import MongoClient;c=MongoClient('127.0.0.1',%d,directConnection=True);db=c.chat\ns=c.start_session() if sys.argv[1]=='tx' else None\nif s:s.start_transaction()\ndb.messages.insert_one({'_id':int(sys.argv[2]),'chat_id':4,'sender':'assistant','body':'Yes.','tokens':25},session=s)\nos.kill(os.getpid(),signal.SIGKILL)" % P
    for how, i in (('two writes', 50000001), ('tx', 50000002)):
        subprocess.run([sys.executable, '-c', code, how, str(i)]); time.sleep(.5); T[how] = {'answer stored': db.messages.count_documents({'_id': i}), 'balance': db.credits.find_one({'_id': 2})['balance']}
    with c.start_session() as s, s.start_transaction(): db.messages.insert_one({'_id': 50000003, 'chat_id': 4, 'sender': 'assistant', 'body': 'Yes.', 'tokens': 25}, session=s); db.credits.update_one({'_id': 2}, {'$inc': {'balance': -50}}, session=s)
    T['finished'] = {'answer stored': db.messages.count_documents({'_id': 50000003}), 'balance': db.credits.find_one({'_id': 2})['balance']}
    s1, s2 = c.start_session(), c.start_session(); s1.start_transaction(); s2.start_transaction(); db.credits.update_one({'_id': 2}, {'$inc': {'balance': -5}}, session=s1)
    try: db.credits.update_one({'_id': 2}, {'$inc': {'balance': -3}}, session=s2); T['conflict'] = 'none'
    except pymongo.errors.OperationFailure as e: T['conflict'] = [e.code, e.details.get('codeName'), e.details.get('errorLabels'), e.details.get('errmsg')]
    s1.commit_transaction(); T['limit in seconds'] = c.admin.command({'getParameter': 1, 'transactionLifetimeLimitSeconds': 1})['transactionLifetimeLimitSeconds']; T['write concern'] = c.admin.command('getDefaultRWConcern').get('defaultWriteConcern'); R['transactions'] = T
    # the small tables as documents, as the page prints them
    save('mongo', R)
finally: p.send_signal(signal.SIGTERM); p.wait(90); shutil.rmtree(D, ignore_errors=True)
