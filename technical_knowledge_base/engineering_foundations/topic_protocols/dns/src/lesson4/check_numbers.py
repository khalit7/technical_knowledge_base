"""The numbers that the lesson's text and drawings write by hand, against the runs in out/. The rest is filled in by fill.py, which has assertions of its own.   python3 lesson4/check_numbers.py"""
import html, json, os, re, statistics as st
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in os.listdir(H + '/out')}
s = open(H + '/../../index.html').read(); s = s[s.index('id="t-read"'):s.index('id="t-adv"')]; T = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))); bad = n = 0
def ok(says, true):
    global bad, n; n += 1; found = re.sub(r'\s+', ' ', says) in T
    if not (found and true): bad += 1; print('WRONG' if found else 'NOT ON THE PAGE', says)
W, N, M, C, K, P, L = (D[k] for k in ('walk', 'no', 'moves', 'computer', 'kept', 'puzzle', 'live')); left = [a[2] for a in L[0]['answers']]
ok('had 60, 40, 14 and 60 seconds left, the first three with the old address', [a['left'] for a in P['asks']] == [60, 40, 14, 60])
ok('It does not see that there were three questions behind it.', set(W['cold questions']) == {3}); ok('This time the resolver asked nobody', set(W['warm questions']) == {0}); ok('Now it needed only 2 questions', all(len(x[2]) == 2 for x in W['other name']))
ok('We did this pair five times', len(W['cold']) == len(W['warm']) == 5); ok('80 + 3 × 20 = 140 ms', abs(st.median(W['cold']) - 140) <= 2); ok('for 172,800 seconds here', '172800' in W['steps'][0])
ok('142', round(W['laptop'][1]['t']) == 142 and len(W['laptop']) == 2); ok('(141 ms here and 142 in the table before', 'Query time: 141 msec' in W['dig'])
ok('at the same moment, second 42. Each had a time to live of 30 s', all(m['moved'] == 42 and m['old'] == 30 for m in M.values())); ok('It did not hear of the new number until second 60', M['hurry.test']['first new'] == 60)
ok('the resolver goes on saying no until about second 30', N['early'][2]['at'] == 20 and N['early'][2]['left'] in (9, 10)); ok('Middle values of five mistyped names.', len(N['typo']) == 10 and {a['questions'] for a in N['typo'][::2]} == {1}); ok('waits 5 s again and gives up: 10 seconds', [round(r['t'] / 1000) for r in C['one silent packets']] == [0, 0, 5, 5] and len(C['only one, silent']['ms']) == 3 and 9990 < st.median(C['only one, silent']['ms']) < 10030)
ok('82 + 80 = 162 ms', st.median(C['first reports an error']['ms']) == 162 and st.median(C['one, fine']['ms']) == 82)
ok('costs one extra trip', 75 < st.median(C['first reports an error']['ms']) - st.median(C['one, fine']['ms']) < 90); ok('costs 5 seconds', 4990 < st.median(C['first is silent']['ms']) - st.median(C['one, fine']['ms']) < 5020)
ok('not a single question left the laptop', C['hosts']['python questions'] == [] and C['hosts']['python'] == '203.0.113.99')
ok('curl printed the same sentence', all('Could not resolve host' in x for x in (C['curl, silent'], C['curl, error'], N['curl']))); ok('timed out', 'timed out' in C['dig, silent']); ok('status: SERVFAIL', 'SERVFAIL' in C['dig, error']); ok('Temporary failure in name resolution', all('Temporary failure' in C[k]['says'] for k in ('only one, silent', 'only one, error')))
ok('every 2 seconds, eight in all', all([p[0] for p in K[k]['places']] == list(range(0, 16, 2)) and {p[2] for p in K[k]['places']} == {200} for k in ('kept', 'new'))); ok('We asked for it 60 times', len(D['kinds']['order']) == 60); ok('NOERROR with no answer line', 'NOERROR' in D['kinds']['no kind'])
V6 = D['ipv6']; ok('At second 45 the resolver still had the address, but no longer the no', all(x[1] == ['question: chat.test. AAAA'] for x in V6['later']) and all(x[1] == [] for x in V6['at once'])); ok('it lived 30 s, while the address lived 60 s', re.search(r'\s30\s+IN\s+SOA', V6['no']) is not None); ok('We repeated it five times', len(V6['later']) == 5)
ok('went to the old place at seconds 0, 2 and 4, and to the new one from second 6 on', [p[0] for p in K['new']['places'] if p[1].endswith('.10')] == [0, 2, 4])
print(n, 'statements,', bad, 'wrong'); raise SystemExit(bool(bad))
