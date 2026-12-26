"""The numbers and quoted behaviour in the lesson's text against the recorded runs (out/*.json).  python3 lesson19/check_numbers.py"""
import html, json, os, re, statistics as st
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: json.load(open(f'{H}/out/{n}.json'))
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', open(H + '/../../index.html').read().split('id="t-adv"')[0], flags=re.S)))); t = re.sub(r' ([,.:;)?])', r'\1', t); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
def ms(o): return [int(x) for x in re.findall(r'^ *(\d+) ms', o['out'], re.M)]
def ev(r): return [json.loads(l[6:])['result'] for l in r['out'].split('\n') if l.startswith('data: ')]
w, o, r, b, L = D('whole'), D('others'), D('raw'), D('box'), D('login'); T = [ms(x) for x in w['runs']]
ok('the whole order', T[0] == [0, 82, 82, 82, 163, 464, 764, 1065, 1066], 'at 464, 764 and 1,065 ms', 'about 82 ms after the order: 80 ms for the trip, and 2')
ok('five runs', len(T) == 5 and max(max(c) - min(c) for c in zip(*T)) <= 2, 'they differ by 2 ms at most')
ok('tools', D('tools')['out'].count('\ncall') == 5 and D('tools')['out'].count('isError') == 1, 'The first call failed', 'Then it took four more', '4 calls that worked')
a, c = ev(r['first']), ev(r['second']); n = a[0]['task']['id']
ok('one number', all(next(iter(e.values()))['taskId'] == n for e in a[1:] + c) and f'"taskId": "{n}"' in r['second']['cmd'] and len(a) == 2, 'There were two', n[:8] + '...')
ok('no number, new task', 'REJECTED' in o['alone']['out']); ok('sent twice', len(set(r['twice_ids'])) == 2, 'and this painter made two')
ok('refused, failed', 'REJECTED' in o['refused']['out'] and 'FAILED' in o['failed']['out'] and 'no pink left' in o['failed']['out'], 'I have no pink left.')
ok('final', '-32004' in o['finished']['err'] and all(b['known'][s]['message'][0]['error']['code'] == -32004 and b['known'][s]['CancelTask'][0]['error']['code'] == -32002 and 'result' in b['known'][s]['GetTask'][0] for s in ('COMPLETED', 'FAILED', 'REJECTED', 'CANCELED')))
k = b['known']['WORKING']['CancelTask'][0]['result']; ok('called off', k['status']['state'].endswith('CANCELED') and len(k['artifacts'][0]['parts']) == 1, 'the first layer was still there', 'One layer, the background')
V = [ms(x) for x in D('leave')]; ok('the broken connection', V[2] == [81, 82, 1582, 1582, 1904, 3987, 4583, 4583] and all(max(c) - min(c) <= 6 for c in zip(*V)) and (1542 + 40, 1582 + 320, 1542 + 1500, 1904 + 2000 + 80, 3042 + 1500, 4542 + 40) == (1582, 1902, 3042, 3984, 4542, 4582), '1,542 + 40 = 1,582', '1,582 + 4 × 80 = 1,902', '1,542 + 1,500 = 3,042', '1,904 + 2,000 + 80 = 3,984', '3,042 + 1,500 = 4,542', '4,542 + 40 = 4,582')
ok('second layer unheard', '/ clouds in blue' in D('leave')[2]['out'].split('3987 ms')[1].split('\n')[0] and 'clouds' not in D('leave')[2]['out'].split('3987 ms')[0])
ok('not found', L['ben asks']['out'] == L['ben asks for nothing']['out'] and 'COMPLETED' in L['ana asks']['out'] and '401' in L['nobody']['out'], 'exactly the same answer')
m = ms(D('album')); A = D('album')['said']; ok('the yes', 4500 < m[3] - m[2] < 4800)
ok('the tries', A[0]['out'].startswith('<form') and A[1]['out'] == A[2]['out'] == 'Wrong password. Nothing is allowed.\n' and A[3]['code'] == 28 and not A[3]['out'] and 'AUTH_REQUIRED' in A[4]['out'] and A[5]['out'].startswith('Thank you') and 'yes, go ahead' in A[3]['cmd'] and 'let me in' in A[2]['cmd'], 'guesses: "let me in"', '"Ana says: yes, go ahead."', '"Wrong password. Nothing is allowed."', '"Thank you. The painter has your answer."')
O = D('album_open'); ok('a page without a password', O['said'][0]['cmd'].endswith(' -d answer=yes') and 'password' not in O['said'][0]['cmd'] and O['said'][0]['out'].startswith('Thank you') and 'COMPLETED' in O['out'])
G = D('album_gone'); ok('the yes without a connection', 'AUTH_REQUIRED' in G['waiting']['out'] and G['yes']['out'].startswith('Thank you') and 'COMPLETED' in G['after']['out'], '100 seconds later still counted')
for q in ('no', 'yes'): X = D('album_late_' + q); ok('a late message, then ' + q, 'Forget the album' in X['said'][0]['cmd'] and X['said'][2]['out'] == X['said'][3]['out'] == 'Nothing waits here.\n' and ('REJECTED' if q == 'no' else 'COMPLETED') in X['said'][4]['out'])
Y = json.loads(D('list')['out'])['result']['tasks']; ok('found again in the list', [x['history'][0]['messageId'] for x in Y] == ['m-second', 'm-first'], 'shows its messages with their messageId')
N, Q, Z, S = D('album_no'), D('album_ask'), D('album_end'), D('album_slow')
ok('her no', 'REJECTED        Ana said no.' in N['out'] and 'artifact' not in N['out'] and N['said'][1]['out'] == 'Nothing waits here.\n', '"Ana said no."')
ok('the album is not forgotten', Q['out'].index('INPUT_REQUIRED') < Q['out'].index('In the evening.') < Q['out'].index('AUTH_REQUIRED') < Q['out'].index('COMPLETED'))
ok('nothing waits after the end', 'CANCELED' in Z['out'] and Z['said'][1]['out'] == Z['said'][2]['out'] == 'Nothing waits here.\n', '"Nothing waits here."')
ok('45 seconds, and the sign of life', ms(S)[3] > 45000 and 'COMPLETED' in S['out'] and D('alive')['out'].count(': ping') == 2, 'every 15 seconds', 'a yes after 45 seconds still arrived')
g = D('gone'); ok('after the program ended', 'INPUT_REQUIRED' in g['before']['out'] and '-32001' in g['after']['out'] and 'Task not found' in g['after']['out'], 'error -32001, "Task not found"')
E = D('early'); ok('the first answer of a fresh program', [x[0] for x in E] == [87, 88, 88] and all(y == 82 for x in E for y in x[1:]) and ms(D('opening'))[1] == 87, 'about 5 ms longer')
ok('asks before a task', 'message    ' in D('first')['out'].split('\n')[1] and 'SUBMITTED' in D('first')['out'].split('In the evening.')[1])
S = json.load(open(H + '/../lab/out/a2a.json'))['signing']; ok('signed card', S['verify_original'] == 'valid' and 'No valid signature' in S['verify_tampered'], 'added three words to it, and the check failed')
v = D('versions'); ok('versions', all(x in t for x in (f"Python {v['python']}", f"a2a-sdk {v['a2a-sdk']}", f"mcp {v['mcp']}", f"httpx {v['httpx']}", f"curl {v['curl']}")))
print('problems', len(bad)); raise SystemExit(bool(bad))
