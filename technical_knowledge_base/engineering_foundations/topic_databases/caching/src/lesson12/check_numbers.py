"""The numbers and answers written into the Reading text, against l12.json. Run: python3 check_numbers.py"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l12.json')); F = D['forced']; R = D['race']; E = D['evict']; C = D['cost']; Q = D['stampede']
S = html.unescape(re.sub(r'<[^>]+>', '', ''.join(open(f'{H}/../parts/20_read_{k}.html').read() for k in 'abcd'))); S = re.sub(r'\s+', ' ', S); n = 0
def ok(c, what):
    global n; n += 1; assert c, what
def says(*t): [ok(x in S, 'not in the text: ' + x) for x in t]
title = lambda s: s and (s if s.startswith('ticket') else json.loads(s)[-1][1])
for k, steps in {'before': 7, 'stale': 7, 'ticket': 10}.items(): ok(len(F[k]) == steps, k)
ok([title(F[k][-1]['cache']) for k in ('before', 'write', 'stale', 'ticket')] == ['Cooking rice', 'Brown rice', 'Cooking rice', 'Brown rice'], 'ends'); ok(F['write'][-1]['database'] == 'Rice, but brown', 'write')
ok(F['stale'][3]['answer'] == 0 and F['stale'][-1]['ttl'] == -1 and F['stale'][5]['value'] == 60, 'stale'); ok(F['ticket'][4]['answer'] == 1 and F['ticket'][5]['answer'] is None and F['ticket'][-1]['ttl'] == 300, 'ticket')
ok(F['ttl'][-1]['cache'] is None, 'ttl'); b = D['balance']; ok((b['start'], b['after request 1'], b['cache'], b['after request 2 wrote cache - 30'], b['end']) == (90, 40, 90, 60, 10), 'balance')
ok(all(v['trials'] == 992 for v in R.values()), 'trials')
says(f"{R['before']['wrong']} of 992", f"{R['write']['wrong']} of 992", f"{R['delete']['wrong']} of 992", f"{R['ttl']['wrong']} of 992", f"{R['ticket']['refused']} late answers")
ok(R['write, no waits']['wrong'] == R['delete, no waits']['wrong'] == R['ticket']['wrong'] == R['version']['wrong'] == R['ttl']['wrong 2.5 s later'] == 0, 'zeros')
ok((E['by hand']['hits'], E['LRU']['hits'], E['LFU']['hits']) == (1, 7, 10), 'walks'); d, l = E['full Redis, default policy'], E['full Redis, allkeys-lru']
ok(d['policy'] == 'noeviction' and l['refused'] == 0 and l['stored'] == 100000 and d['evicted'] == 0, 'policy'); says(f"{d['stored']:,}", f"{d['refused']:,}", f"{l['evicted']:,}")
w = C['who asks']; ok((round(w['share of 1%'] * 100), round(w['share of 10%'] * 100)) == (16, 42), 'skew'); says(f"{w['requests']:,}", '16% of them', '42%')
says(f"{C['list, no index']['pages']:,}", f"visits {C['list, index']['pages']} pages", f"{C['tokens used, user 778']['pages']:,}"); ok(round(C['all lists']['bytes'] / 1e6) == 32, 'all lists')
q = lambda k: {x['queries, counted by the server'] for x in Q[k]}; ok((q('nothing'), q('single flight'), q('4 programs'), q('4 programs, ticket')) == ({200}, {1}, {4}, {1}) and len(Q['nothing']) == 5, 'stampede')
ok(round(Q['nothing'][0]['pages'] / 1e6, 1) == 14.8 and Q['1,000 copies, random part']['most in one second'] == 26 and Q['1,000 copies, fixed']['most in one second'] == 1000, 'ends'); says('14.8 million', 'second had 26')
t = D['single flight tests']['the first caller is cancelled']; ok(t['queries'] == 1 and t['answers'].count('answer') == 4, 'cancelled')
p = D['ticket program']; ok(p['ordinary'] == D['programs']['cache_aside'] and p['puzzle'].endswith("hit [[2, 'A poem'], [1, 'Rice again']]\n"), 'ticket program')
m = json.load(open(H + '/../inputs/sem.json')); v = m['models']['sentence-transformers/all-MiniLM-L6-v2']['qqp_pairs']; i = m['thresholds'].index(0.9); ok((round(v['tpr'][i] * 100), round(v['fpr'][i] * 100)) == (42, 6), 'semantic'); says(f"{m['qqp_pairs']:,} pairs")
h = {x['a']: x for x in m['hand_pairs']}
for a, s, g in (('Can I cancel my order?', '0.917', False), ('Flights from New York to Paris', '0.997', False), ('What is your refund policy?', '0.735', True)): ok(f"{h[a]['sim']:.3f}" == s and h[a]['same_answer'] is g, a); says(s, h[a]['b'])
x = D['extras']; a = x['away']; ok(a['stopped']['returns'] is None and a['stopped']['ms'] < 1 and 95 < a['hangs']['ms'] < 120, 'Redis away')
ok(x['flight']['callers'] == 200 and x['flight']['asked'] == x['flight']['asked after one more call'] == x['once']['asked'] == x['once']['owner died: asked'] == 1 and x['late'] == {'store': None, 'afterwards': None}, 'flight, once, late')
ok(all(D['just before'][k]['DEL'] == 1 and D['just before'][k]['copy after'] is None for k in ('stale', 'ttl', 'ticket')), 'just before'); ok(all(828 - 737 >= abs(R[k]['wrong'] - v) for k, v in D['race, a second set']['wrong'].items()), 'second set'); ok(x['together']['20 at once ms'] / 1000 > .2, 'together')
t = D['threads']; ok(t['loads with the lock, most'] == 1 and t['left'] == 0 and min(t['loads without the lock']) > 1, 'threads')
ok(R['before, two renames']['wrong'] == R['delete, two renames']['wrong'] == R['write, a load, no waits']['wrong'] == R['delete, two renames, no waits']['wrong'] == 0, 'pairs'); says(f"{R['write, a load']['wrong']} of 992")
t = D['single flight tests']; ok([len(a) for a, _ in t['steps']] == [0, 1, 1, 1, 0] and [b for _, b in t['steps']][1:] == [[1], [1, 2], [2], []] and t['request 2 has'] == 'answer', 'steps'); ok(set(t['without shield, the first caller is cancelled']['answers']) == {'CancelledError'}, 'no shield')
b = D['who stored the wrong copies']; ok(D['race, a third set']['wrong']['write, a load'] == D['race, a third set']['wrong']['delete'] == 182, 'third set'); ok(b['rename'] == 0 and b['load'] > 100, 'who'); ok(D['extras']['flight']['another user, as the database says'], 'another user')
t = D['extras']['three requests']; ok([(len(a), b, c) for a, b, c in t['steps']] == [(1, False, 1)] * 4 + [(0, True, 1)] * 2 and t['got'] == ['CancelledError', 'list', 'list'], 'three requests')
t = D['when the load read and stored']; k = 'of them: read before COMMIT and stored after the delete'; ok(all(x[k] >= .99 * x['wrong'] for x in t.values()) and t['before']['wrong copies stored within 5 ms'] > 30 * t['delete']['wrong copies stored within 5 ms'], 'early delete')
t = D['version counter thrown out']; ok(t[3] == ['chats:1:v0', 'hit', 'Cooking rice'] and t[4] == ['chats:1:v1', 'hit', 'Brown rice'], 'counter')
print(n, 'checks, all pass')
