"""The numbers and answers written into the Reading text, against l16.json. Run: python3 check_numbers.py"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l16.json')); P, M, C, R, B = D['pg'], D['mongo'], D['cass'], D['redis'], D['hand']
S = html.unescape(re.sub(r'<[^>]+>', '', ''.join(open(f'{H}/../parts/20_read_{k}.html').read() for k in 'abcd'))); S = re.sub(r'\s+', ' ', S); n = 0
def ok(c, what):
    global n; n += 1; assert c, what
def says(*t): [ok(x in S, x) for x in t]
f = lambda x: f'{x:,}'
pages = {k: P[k]['pages'] for k in P if isinstance(P[k], dict) and 'pages' in P[k]}
want = {'no index': 158069, 'index chat_id': 177, 'index chat_id, sent_at, id': 22, 'index with INCLUDE': 5, 'one document': 10, 'after CLUSTER': 7, 'after CLUSTER and 20,000 new messages, 50 of them here': 54, 'index chat_id, sent_at, id: chat 500025': 13, 'owner: latest 50 over all chats': 254}
for k, v in want.items(): ok(pages[k] == v, k); says(f(v))
c = P['chat']; ok(c['messages'] == 587 and c['table pages with the 50'] == 17 == len(B['pages of the latest 50']) and c['table pages with all'] == 173 == len(B['pages of the chat']) and c['chats with more than 50 messages'] == 15756, 'chat'); says(f"{f(17 * 8192)} bytes, for {f(c['bytes of the 50 bodies'])} bytes", '15,756')
ok(P['index chat_id, sent_at, id']['tree']['pages per level, root first'] == [1, 2, 236, 49262], 'tree'); says('1 root, 2 pages, 236 pages and 49,262 leaves')
ok(round(P['index chat_id, sent_at, id']['size']['bytes'] / 1e6, 1) == 405.5 and round(P['index with INCLUDE']['size']['bytes'] / 1e9, 2) == 1.23 and round(158069 * 8192 / 1e9, 2) == 1.29, 'sizes'); says('405.5 MB', '1.23 GB', '1.29 GB', f(P['one document']['stored']))
w = P['one new message']; ok(sorted(w['row']['log bytes'][1:])[2] == 247 and abs(w['long document']['log bytes'][1] - 28460) < 20 and 1750 < w['document of 6 messages']['log bytes'][3] < 1900, 'log'); ok('23503' in json.dumps(P['rules']), '23503')
a, b = M['a document for each message'], M['a document for each chat']; ok((a['docsExamined'], b['docsExamined']) == (50, 1), 'documents'); x, y = a['bytes of the documents read'], b['bytes of the documents read']; ok(round(y / x) == 11 and round(y / 587) == 142, 'divisions'); says(f'{f(y)} ÷ 587')
ok(M['wall']['messages'] == 15515 and M['wall']['error'] in S, 'wall'); j = {k: M['one new message'][k][-2]['journal'] for k in M['one new message']}; ok(j['pushed into the chat of 587'] == 541 and j['pushed into a chat of 6'] == 539, 'journal')
t = M['transactions']; ok([(t[k]['answer stored'], t[k]['balance']) for k in ('two writes', 'tx', 'finished')] == [(1, 90), (0, 90), (1, 40)] and t['limit in seconds'] == 60 and t['conflict'][0] == 112, 'transactions')
ok(C['latest 50']['rows'] == 50 and any('Read 50 live rows' in q for q in C['latest 50']['trace']) and C['filtering']['live rows read'] == M['messages'] == R['memory for the sample']['messages'] == 1005496 and C['filtering']['rows'] == C['with a secondary index']['rows'] == 587, 'cassandra'); says('1,005,496', '96,965')
h = C['hand']; ok(re.search(r'message="(.*)"', h['refused']['error'])[1] in S, 'refused'); ok(h['after the kill'] == {'chat 1': [[9], [6], [4], [2], [1]], 'Emma': [[6], [4], [3], [2], [1]]}, 'kill'); ok([q['answer'] for q in h['condition']] == [[{'applied': True}], [{'applied': False, 'balance': 40}]], 'condition'); ok(h['since 3 March'] == [[6]] and 'cannot be restricted' in h['refused, chat and id']['error'] and h['chat 99, the same key twice'] == [[11, 'something else']], 'check yourself')
for q, k in D['tokens']['messages']: says(f(k))
ok(sum(k for _, k in D['tokens']['messages']) == 1005496 and D['tokens']['small chats'] == {'1': 2, '2': 2, '3': 4, '4': 2}, 'machines')
ok(R['latest 50']['bytes'] == 7535 and round(R['memory for the sample']['bytes'] / 1e6, 1) == 174.8 and round(R['memory for the sample']['bytes'] / 1005496 * 1e7 / 1e9, 1) == 1.7, 'redis'); says('7,535 bytes', '174.8 MB')
ok([[q['left'] for q in v['runs']] for v in R['killed'].values()] == [[0] * 3, [1000] * 3, [1000] * 3], 'killed'); u = R['from the answer to the disk']; ok((round(u['everysec']['median ms']), round(u['everysec']['longest ms']), u['always']['median ms'], u['always']['longest ms']) == (585, 993, .1, .2), 'disk'); says('585 ms, at most 993 ms')
g = P['agent state']; ok(g['no index'][0] == 1429 and g['expression index'][:2] == [100, 102] and g['GIN'][:2] == [100, 131], 'agent'); says('102 pages instead of 1,429')
K = D['more']; M = K['mongo']; q = M['restarted before each question']; pc = lambda z, t: (z[t]['pieces with documents'], round(z[t]['pages, bytes'][1], -4)); ok(q[0]['chat'] == 216497 and [pc(q[0], t) for t in ('messages', 'chats', 'buckets')] == [(4, 440000), (1, 110000), (1, 120000)], 'cold')
ok(round(M['one long document']['7044']['pages, bytes'][1], -4) == 1010000, 'long read'); says('440,000 bytes', '110,000 bytes', '1,010,000 bytes', '120,000 bytes', '87 in its newest'); ok(587 - 500 == 87 and 587 * 12 == 7044, '87')
v = M['one message, then a checkpoint']; pk = lambda k: {z['its file, packed'] for z in v[k]['cost']}
for k in ('its own document', 'chat of 6', 'chat of 587'): ok(pk(k) == {49152}, k)
ok(pk('chat of 7,044') == {278528} and v['nothing']['cost'][0]['its file, packed'] == 0 and max(pk('chat of 7,044, 100 messages before the checkpoint')) // 1000 == 282, 'packed'); says('49,152 bytes', '278,528 bytes', 'about 283,000')
for k in ('chat of 6', 'chat of 587', 'chat of 7,044'): says(f(v[k]['document']) + ' bytes')
ok({z['log'] for z in v['chat of 587']['cost']} == {541} and all(22800 < z['log'] < 22900 for z in v['a single server, chat of 587']['cost']), 'log'); ok(round(16777216 / 145, -3) == 116000, '145'); says('16,777,216 ÷ 145'); ok(K['cass']['asked for a quorum'] == [6, 4], 'quorum')
w = K['why']; ok(w['index on chat_id']['tree']['levels'] == 3 and w['index on chat_id']['pages, chat of 587'] == 177 and w['chats']['every tenth'] == 100000 and w['chats']['every tenth, with messages'] == 96965, 'C1, C5')
ok(w['the 50 as Redis keeps them']['bytes'] == 7535 and w['the 50 as Redis keeps them']['texts'] == 3177 and w['documents']['the new message'] == 99 and round(w['documents']['average of the 50']) == 150, 'C2, C4'); ok(all(max(z) <= 32768 and z.count(4096) == 4 and len(z) == 5 for z in w['one checkpoint, write by write']), 'C3'); ok(sum(z['messages']['pieces with documents'] == 1 for z in q) == 2, 'two of ten')
i, used = 0, 0      # the wall for messages of 142 bytes less their array key (1 byte for each digit)
while used < 16777216: used += (y - sum(len(str(j)) for j in range(587))) / 587 + len(str(i)); i += 1
ok(round(i, -3) == 116000, i); says('about 116,000')
z = K['pg']['prose in the INCLUDE index']; ok(z['4500'] == 'stored' and z['5000'] in S, 'prose'); ok(K['pg']['20,000 new messages'] == {'table pages with the newest 50': 50, 'pages': 54}, '54'); ok(P['sample: index']['pages'] == 10, '10')
ok([round(P[k]['ms'], 2) for k in ('index chat_id', 'index chat_id, sent_at, id')] == [.11, .01] and 250 < P['no index']['ms'] < 350, 'times'); ok(K['redis']['everysec']['middle'] // 1000 == 76 and 90 < K['redis']['always']['middle'] < 115, 'redis rate')
ok(K['cass']['default level of the Python driver'] == 'LOCAL_ONE' and "'16'" in K['cass']['compression'] and K['cass']['the write with the earlier time sent last'] == [[11, 'later']] and round(16384 / (73457 / 587)) == 131, 'cass more')
ok(round(1e6 / 86400) == 12 and round(1e7 / 158069) == 63, 'rates'); print('ok', n)
