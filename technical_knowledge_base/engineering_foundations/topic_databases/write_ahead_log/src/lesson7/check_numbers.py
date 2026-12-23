"""The numbers written into the Reading text and Advanced, against l7.json. Run: python3 check_numbers.py"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l7.json')); P = H + '/../parts/'
def text(*f): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', ''.join(open(P + x).read() for x in f))))
S = text(*(f'20_read_{k}.html' for k in 'abcd')); A = text('30_tab_adv_a.html', '30_tab_adv_b.html'); n = 0; c = lambda v: f'{v:,}'; mb = lambda b: f'{b / 1e6:.1f}'
def ok(t, what):
    global n; n += 1; assert t, what
def says(T, *t): [ok(str(x) in T, x) for x in t]
def row(T, *cells): ok(' '.join(map(str, cells)) in re.sub(r'\s+', ' ', T), cells)
K = D['charge']; R = [(r['from'], r['to']) for r in K['records']]
ok(R == [(0, 72), (72, 136), (136, 208), (208, 248)], 'records'); ok(list(K['page position on disk after the kill'].values()) == [-488, -424, 208], 'after the kill'); ok(list(K['page position in memory after the commit'].values()) == [72, 136, 208], 'in memory')
for r in D['one_flush']: row(S, *[c(r[z]) for z in ('rows changed', 'pages changed', 'bytes of those pages', 'bytes of log', 'flushes')])
for r, k in zip(D['checkpoints'][:3], ('none', '3', '19')):
    row(S, k, mb(r['bytes of log']) + ' MB', f"{r['of these images'] / r['bytes of log']:.0%}", mb(r['log to replay after the kill']) + ' MB'); says(A, c(r['bytes of log']), c(r['of these images'])); ok(r['nothing lost'], 'lost')
    says(S, mb(r['log to replay after the kill']) + ' MB'); says(A, c(r['log to replay after the kill']))
for r, k in zip([r for r in D['checkpoints'] if r['full_page_writes'] == 'off'], ('none', '3', '19')):
    row(S, k, c(r['pages written back by them']), mb(r['log to replay after the kill']) + ' MB'); says(A, c(r['log to replay after the kill']), c(r['bytes of log'])); ok(r['nothing lost'] and not r['of these images'], 'off')
for r in D['group']:
    row(S, r['clients'], r['commits per flush, median']); [says(A, f"{x['commits']:,} / {x['flushes']:,}") for x in r['runs']]
L = [x['lost'] for x in D['asynchronous']['30,000']]; ok(min(L) == 413 and max(L) == 656, 'lost'); says(A, '413 to 656')
for k, v in D['asynchronous'].items(): [ok(x['the same in both tables'] and x['the first ones'], k) for x in v]
ok(all(x['lost'] == 1000 for x in D['asynchronous']['1,000']) and all(x['lost'] == 0 for x in D['asynchronous']['1,000, then one normal commit']), 'thousand')
for r in D['scattered']: says(A, *(f"{r[k] / 1e6:.{1 if r[k] > 1e6 else 2}f} MB" for k in ('first', 'again')))
G = D['load']; says(S, *(mb(G[k]) + ' MB' for k in ('table', 'indexes', 'log')))
F, N = G['one insert after a checkpoint'], G['the next insert']; says(A, *(c(x['bytes']) for x in F + N), c(sum(x['bytes'] for x in F)), sum(x['bytes'] for x in N))
Z = D['puzzle']; j = json.dumps(Z); [ok(x in j, x) for x in ('0/1C2A478', '0/1C549C0')]; ok(0x1C549C0 - 0x1C2A478 == 173384, 'span'); says(S, '173,384', '1C2A478', '1C549C0', '1,500 records')
for a, z, b_ in (('0', '72', '72'), ('72', '136', '64'), ('136', '208', '72'), ('208', '248', '40')): says(S, f'{a} {z} {b_}')
row(S, 'charges', '−488', 72); row(S, 'index on charges', '−424', 136); row(S, 'credits', 208, 208)
h = lambda q: int(q.split('/')[1], 16); I = [[h(r['end']) - h(r['start']) for r in x] for x in D['image']['changes']]; ok(I[0] == [7120, 40] and all(x == [72, 40] for x in I[1:]), 'image'); row(S, 'first', '7,120', 40, '7,160'); row(S, 'each', 72, 40, 112)
U = D['not_kept']; ok(U['before']['rows of an unlogged table'] == 100 and U['after']['rows of an unlogged table'] == 0, 'unlogged'); says(S, 'from 100 rows to 0')
for r, t in zip(D['group'], (460, 1100, 3700, 9200)): ok(abs(r['commits per second, median'] / t - 1) < .02, t); says(S, f'about {t:,}'); ok(all(400 <= x['flushes'] / 3 <= 600 for x in r['runs']), 'flushes/s')
ok(all(x['seconds'] == .02 for x in D['asynchronous']['1,000']) and all(.45 < x['seconds'] < .55 for x in D['asynchronous']['30,000']), 'seconds'); says(S, 'in 0.02 s', 'in about 0.5 s')
J = open(P + '51_js_wl_figs.js').read(); ok(9 * 8192 == 73728 and 3 * 8192 == 24576 and list(K['page position on disk before'].values())[2] == -352, 'figures'); [ok(x in J, x) for x in ('73,728', '24,576', "'208'", "'−352'")]
Q = D['pile']; T = [r['lost'] for r in Q]; ok(all(r['the first ones'] and r['the same in both tables'] and .35 <= r['seconds'] <= .6 and 168.5 < r['bytes of log for each'] < 169.5 for r in Q) and [r['answered'] for r in Q] == list(range(21000, 31000, 1000)), 'pile'); says(S, f'{min(T)} to {max(T):,}', 'all 13 runs'); says(A, ', '.join(c(x) for x in T[:-1]) + f' and {T[-1]}', *(f"{min(r[k] for r in Q):,} to {max(r[k] for r in Q):,}" for k in ('bytes not written', 'bytes not flushed'))); ok(6150 < 1048576 / 169 < 6250 and max(T) < 6205, '6,200')
X = D['unfinished']; ok(X["Karim's rows in the file after the kill"] == [{'balance': 90, 'written by': 753, 'ended by': 804}, {'balance': 58, 'written by': 804, 'ended by': 0}] == X["Karim's rows in the file after the restart"] and X['SELECT after the restart'] == [[90]] and X['charges after the restart'] == [[2, 1, 90], [5, 3, 28]] and X['its number'] == 804 and X['balance seen by the open transaction'] == 58, 'unfinished'); row(S, 'balance 90', 753); row(S, 'balance 58', 804)
Y = D['charge_real'][0]; ok(Y['bytes of log'] == 408 and Y['pages'] == 5, 'real charge'); says(S, '408 bytes'); Y = D['groups']; ok(Y['commits'] == 12195 and Y['bursts'] == 1542 and Y['clients shared with the next, %'] == .02 and Y['with the next but one, %'] > 99, 'groups')
Y = D['flushes_big']; ok(min(r['flushes by all'] for r in Y) == 5 and max(r['flushes by all'] for r in Y) == 8, 'big'); says(S, '46 to 61 MB', '5 to 8 flushes'); Y = D['recovery_time']; ok([(round(r['bytes'] / 1e6), round(r['redo, seconds'], 1)) for r in Y] == [(170, .4), (622, 1.3)], 'time'); says(A, *(c(r['bytes']) for r in Y)); says(S, 'after 546 MB'); ok(D['checkpoint_start']['megabytes of log since the last'] == 546, 'start')
Y = [r['median'] for r in D['waiting']]; ok([round(Y[1] / Y[0]), round(Y[3] / Y[2])] == [85, 61], 'factors'); says(S, '85 times', '61 times'); Y = D['load_ways']; says(S, mb(Y[1]['log']) + ' MB', mb(Y[2]['log']) + ' MB'); ok(U['before']['rows inserted into st, as counted'] == 50 and U['after']['rows inserted into st, as counted'] == 0, 'statistics')
Y = D['kinds']; q = Y['20,000 random']['count, bytes, of these images']; ok(round(q['Heap2 PRUNE_ON_ACCESS'][1] / 1e6, 1) == 1.1 and 7 < 20000 / q['Btree INSERT_LEAF'][0] < 8.5 and round((20000 * 72 + 200 * 40) / 1e6, 1) == 1.4, 'kinds'); says(S, '1.1 MB', '1.4 MB, not 3.2')
q = Y['one of pile']['count, bytes, of these images']; ok(q['Heap INSERT'][:2] == [2, 128] and q['Transaction COMMIT'][1] == 40, '64 + 64 + 40'); q = Y['100,000 at once']['count, bytes, of these images']; ok(q['Heap UPDATE'][0] > 97000 and q['Heap LOCK'][0] > 97000 and q['Btree INSERT_LEAF'][0] > 97000 and sum(x[2] for x in q.values()) > 1e7, 'three records'); ok(0x1C549C0 - 0x1C54998 == 40, 'last record')
ok(1073741824 / 1.9 // 1e6 == 565 and int(1073741824 / 1.9 / 16777216) == 33 and round(33 * 16777216 / 1e6) == 554, 'A5')
print(n, 'checks, all pass')
