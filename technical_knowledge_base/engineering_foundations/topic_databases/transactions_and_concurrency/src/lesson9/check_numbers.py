"""The numbers and answers written into the Reading text, against l9.json; also that no figure's step list outruns its record. Run: python3 check_numbers.py"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l9.json')); R = D['runs']
S = html.unescape(re.sub(r'<[^>]+>', '', ''.join(open(f'{H}/../parts/20_read_{k}.html').read() for k in 'abcd'))); S = re.sub(r'\s+', ' ', S)
end = lambda n: R[n]['at the end']; step = lambda n, i: R[n]['steps'][i - 1]; n = 0
def ok(c, what):
    global n; n += 1; assert c, what
def says(*t): [ok(x in S, x) for x in t]
ok(D['server'] == '18.7' and D['default level'] == 'read committed', 'server')
ok(D['killed'] == {'without': [9, 90], 'with': [8, 90]}, 'killed')
ok([x['others'] for x in D['transaction']] == [[8, 90]] * 3 + [[9, 40]] and [x['request 1'] for x in D['transaction']] == [[8, 90], [9, 90], [9, 40], [9, 40]], 'transaction')
E = D['error']['steps']; ok([x.get('code') for x in E] == [None, None, '23514', '25P02', None] and E[4]['status'] == 'ROLLBACK' and D['error']['at the end'] == [8, 90], 'error'); says(E[2]['error'], E[3]['error'])
for k, v in {'lost': [60], 'repair update': [10], 'too much': [40], 'repair lock': [10], 'repair level': [10], 'level, first rolls back': [60], 'serializable, lost': [40], 'report RC': [400, 190],
             'skew RC': [4], 'skew RR': [4], 'skew SER': [3], 'skew mixed': [4], 'skew other user': [3], 'skew lock RC': [3], 'skew lock RR': [4]}.items(): ok(end(k) == v, k)
ok(step('too much', 4)['status'] == 'UPDATE 0', 'UPDATE 0'); ok(step('level, subtract', 7)['code'] == '40001', 'subtract'); ok(step('serializable, lost', 6)['code'] == '40001', 'ser lost')
ok(step('repair level', 6)['error'] in S and step('skew SER', 8)['error'] in S and step('skew SER', 8)['code'] == step('skew other user', 8)['code'] == '40001', '40001')
for k, v in {'report RC': 190, 'report RR': 90, 'report SER': 90}.items(): ok(step(k, 2)['rows'] == [[500]] and step(k, 7)['rows'] == [[v]], k)
says('500 + 190 = 690', '500 + 90 = 590', '400 + 190 = 590')
ok([step('snapshot starts', i)['rows'][0][0] for i in (3, 5, 7)] == [40, 40, 20], 'snapshot'); ok(step('read uncommitted', 4)['rows'] == [[90]], 'read uncommitted')
ok(step('skew lock RC', 8)['rows'] == [[3]] and step('skew lock RR', 8)['rows'] == [[2]] and step('skew SER', 10)['rows'] == [[3]], 'gate')
ok(D['reserve'] == [90, 50, 58] and D['retry']['balance each time'] == 10 and len(D['retry']['all']) == 5 and all(x.count('refused: 40001') == 1 and x.endswith('to 10\n') for x in D['retry']['all']), 'programs')
ok(D['two users, index'] ['rows'] == 10000 and all(c == ['COMMIT', 'COMMIT'] for c in D['two users, index']['commits']) and 'Index' in D['two users, index']['plan'], 'index')
ok(D['retry']['printed'].startswith('charged 50'), 'the prose describes the printed run')
ok(step('level, for update', 7)['code'] == '40001' and step('snapshot starts at an UPDATE', 4)['rows'] == [[90]] and step('skew SER, early', 7)['code'] == '40001', 'new runs')
w = R['who waits']['steps']; ok(w[2]['rows'] == [[90]] and 'waits for' not in w[2] and 'waits for' not in w[3] and 'waits for' in w[4], 'who waits')
ok(D['job'] == {'reserved': 50, 'job at once': 'UPDATE 0', 'job after 11 minutes': 'UPDATE 1', 'given back': 90, 'settle afterwards': 'UPDATE 0', 'at the end': [8, 90]} and D['reserve messages'] == 9, 'job')
ok(D['update 0, committed'] == [9, 40], 'unpaid'); ok(D['outbox'] == {'balance after a rollback': 90, 'rows after a rollback': 0, 'committed': [1, 40], 'mails': 2, 'left to send': 0}, 'outbox')
ok(D['isolation_level: two blocks, then a plain statement'] == ['serializable', 'serializable', 'read committed'] and D['retry inside an open transaction'] == [90, '40001'] * 3, 'psycopg')
ok(all(x == ['COMMIT', '40001'] for x in D['users 100 and 101, index']), 'neighbours')
ok(not any('error' in x for x in R['SER, one way']['steps']) and end('SER, one way') == [4], 'one way')
print(n, 'checks, all pass')
