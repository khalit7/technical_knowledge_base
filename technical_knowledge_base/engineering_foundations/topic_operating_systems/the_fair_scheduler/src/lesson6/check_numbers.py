"""The numbers written by hand in the text against the recorded runs (out/*.txt), the rules of rules68.py and plain arithmetic.  python3 lesson6/check_numbers.py"""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: open(f'{H}/out/{n}.txt').read(); sys.dont_write_bytecode = True; sys.path.insert(0, H); import rules68 as r
s = open(H + '/../../index.html').read(); s = s[s.index('id="t-read"'):s.index('id="t-fair"') if s.index('id="t-fair"') > s.index('id="t-read"') else None]
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</(td|th|p|li|h\d|div)>|<br>', ' ', re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S))))); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
near = lambda a, b, e=.006: abs(a - b) <= e
ok('weights of nice 0 and 5', near(1024 / 1359 * 6, 4.52) and near(335 / 1359 * 6, 1.48) and near(1024 / 1359, .753, .0006) and near(335 / 1359, .247, .0006), '1024 / 1359 = 0.753', '0.247 × 6 s = 1.48 s')
ok('steps of nice', near(1024 / 820, 1.25) and near(1.25 ** 5, 3.05) and near(1024 / 335, 3.06), '1024 / 820 = 1.25', '= 3.05', '1024 / 335 is 3.06')
q = [1024, 335, 110]; ok('small weights', [round(100 * x / sum(q)) for x in q] == [70, 23, 7], 'That is 70%, 23% and 7% of their sum')
ok('three programs', round(1024 / 2383 * 100) == 43 and round(335 / 2383 * 100) == 14 and re.search(r'nice 0 0 5\n.*2\.58 s.*\n.*2\.58 s.*\n.*0\.84 s', D('turns')), '2.58 s, 2.58 s and 0.84 s of 6 s')
ok('nice 10', round(110 / 1134 * 100) == 10, '110 / (1024 + 110) = 10%')
ok('virtual runtime of nice 5', round(1233 * 1024 / 335) == 3769, '1233 × 1024 / 335 = 3769')
g = [tuple(map(float, x)) for x in re.findall(r'virtual runtime \+([\d.]+) ms.*\n.*virtual runtime \+([\d.]+) ms', D('vclock'))]; ok('virtual runtimes stay together', len(g) == 3 and all(abs(a - b) < 1.2 for a, b in g), 'The same, to about 1 ms'.replace('The same', 'The virtual runtimes are the same'))
import fill   # writes nothing but the data part
S = fill.S; order = ' '.join(x['who'][0].upper() for x in S[:-1]); old = fill.small(True); oo = ' '.join(x['who'][0].upper() for x in old[:-1])
ok('hand-made schedule', order == 'T E T T N T T E T T' and oo == 'T E N T T T E T T T', order, oo)
ok('its text', all(f"{x['t']} ms, V = {x['V']:g}: {'all are even' if x['t'] == 140 else 'the ' + x['who']}" in t for x in S), 'the trainer had 7, the evaluator 2, the notebook 1')
ok('all owed times add up to 0', all(abs(sum(x['owed'])) < 1e-9 for x in S))
def wait(q):   # the trainer's longest time without the CPU
    e, m = 0, 0
    for x in q[:-1]:
        if x['who'] == 'trainer': m = max(m, x['t'] - e); e = x['t'] + 14
    return m
ok("trainer's longest wait", wait(S) == 14 and wait(old) == 28, 'the trainer stands there from 14 to 42 ms')
h = D('by_hand'); L = [l for l in h.split('\n') if l.strip()]; ok('by_hand.py prints the schedule', len(L) == 10 and all(x['who'] in l for x, l in zip(S, L)))
x = [int(n) for n in re.findall(r'nice  5: 1\.48 s, switched out (\d+)', D('turns'))]; ok('turns', all(490 < n < 510 for n in x) and re.search(r'8\.51 ms per turn', D('turns')), 'stopped about 500 times: 1.48 s / 500 = 3 ms', '4.52 s / 531 = 8.5 ms per turn')
w = r.sleeper('0.02')[0][2]['waits']; first = sum(v >= .1 for v in w[:10]); ok('first ten wake-ups', first == 6, 'it stands in the queue at six of its first ten wake-ups and then hardly ever')
b = r.sleeper('0.02', until=400)[2]; c = r.sleeper('1', until=400)[2]; ok('owed about 3 ms', 2.7 < [l for tt, l, *_ in b if tt < 140][-1] < 3.2, 'The notebook is owed 3.1 ms')
ok('price of a turn', near(.02 * 2 / 3, .013, .001) and near(1 * 2 / 3, .7, .05), '0.02 × 2/3 = 0.013 ms', 'about 0.7 ms', '1 / 0.013 = 75 turns')
M = json.loads(re.search(r'FSD=(.*);', open(H + '/../parts/40_js_fs_data.js').read())[1])['wake']
ok('two worked wake-ups', M[0]['owed'] == [-2.0, -1.1, 3.1] and M[0]['first'] and M[1]['owed'] == [-.3, .7, -.3] and not M[1]['first'], 'here 2.0 and 1.1', 'Its note reads -0.3', 'is owed 0.7 ms and goes on')
W1 = r.sleeper('1')[0][2]; ok('its round of 8 ms', near(float(sum(W1['waits']) / len(W1['waits'])), 2, .05) and 6.9 < W1['waits'][1] < 7.05 and all('12.51%' in l for l in D('wake').split('\n') if ' 1.00 ms' in l), '5 asleep + 2 in the queue + 1 of work = 8 ms', 'this time for 7 ms')
L = lambda k: [int(x) for x in re.findall(r'within 3 ms, (\d+) later', D('guest_wake').split('- asked')[k])]; ok('slice of its own', sorted(L(0))[1] == 201 and sorted(L(1))[1] == 2, 'the usual one (2.1 ms) 201', '0.1 ms, asked for 2', '532 wake-ups at once without asking, 530 with')
ok('late slice', S[5]['d'][0] == 8 and S[6]['V'] == 8.4 and S[5]['who'] == 'trainer', 'is due at V = 8 and ends at V = 8.4')
# the notebook of the small machine wakes at 42 ms
v = dict(T=4., E=7., N=42 / 9); d = dict(T=6., E=14., N=42 / 9 + 14); W = dict(T=7, E=2, N=1); tt = 42
while True:
    V = sum(W[k] * v[k] for k in v) / 10; n = min((k for k in v if v[k] <= V + 1e-9), key=lambda k: d[k])
    if n == 'N': break
    v[n] += 14 / W[n]; d[n] = v[n] + 14 / W[n]; tt += 14
ok('notebook that wakes at 42', tt == 112, 'It runs at 112 ms', 'V = 42 / 9 = 4.67', '4.67 + 14 = 18.67')
q = D('guest_settings').split('\n'); ok('the guard', q[:2] == ['1000000', '950000'] and D('realtime').rstrip().endswith('1000000\n950000') and 'runtime 50000000' in D('guest_settings'), '950,000 of 1,000,000 microseconds')
ok("refused", "chrt: failed to set pid 0's policy: Operation not permitted\nexit code 1" in D("realtime"), "chrt: failed to set pid 0's policy: Operation not permitted")
ok('interview', True, '98% of the wake-ups were served at once with 0.02 ms of work, and only about one in five with 1 ms')
print('numbers:', len(bad), 'bad'); sys.exit(bool(bad))
