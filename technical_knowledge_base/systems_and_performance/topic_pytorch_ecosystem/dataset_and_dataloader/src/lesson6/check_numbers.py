"""Numbers and claims written by hand in the text and the figures of lesson 6, against l6.json, card.json and by hand. usage: python -B lesson6/check_numbers.py"""
import html, json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l6.json')); K = json.load(open(H + '/card.json')); P = D['programs']; n = 0
raw = open(H + '/../../index.html').read()
sq = re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', raw, flags=re.S))))
def ok(cond, what):
    global n; n += 1; assert cond, what
def says(*parts):
    for p in parts: ok(p.replace(' ', '') in sq, 'not on the page: ' + p)
# the opening
r = K['runs']; ok([r[w]['batches ready'] for w in '012'] == [0, 0, 99] and 390 < r['1']['pages ready'] < 495 and len({str(v['loss first, last']) for v in r.values()}) == 1, 'card'); ok(all(abs(v['ms of a step: median, 5th, 95th of 100'][0] - 50) < 2.5 for v in r.values()) and r['1']['ms of a step: median, 5th, 95th of 100'][0] < 50 and r['1']['seconds for the 100 steps'] < r['0']['seconds for the 100 steps'], 'step'); says('ready 99 times', f"one worker made {r['1']['pages ready']} pages ahead, 4 or 5 of the 8", 'the median of the 100 steps was 49 ms')
ok("['no worker',0],['one worker',0],['two workers',99]" in raw, 'opening figure')
r_pages = r['1']['pages ready']
# 1, 2
s = 'seehesees'; ids = ['ehs'.index(c) for c in s]; ok([l.split(' ', 1)[1] for l in P['ask']['out'].split('\n')[1:]] == [f'{ids[i:i+4]} {ids[i+1:i+5]}' for i in range(5)], 'windows'); ok(128757 - 64 == 128693 and divmod(128693, 8) == (16086, 5) and 16086 * 8 == 128688 and P['count']['out'].split() == ['128693', '16087', '16086'], 'count')
ok(P['by_hand']['out'].startswith('order [4, 0, 1, 3, 2]') and 'ORD=[4,0,1,3,2]' in raw and D['once'] is True, 'order')
# 3
t = [[1, 6, 3], [2, 1, 2], [3, 4, 1]]; loss = lambda a, b: -math.log(t[a][b] / sum(t[a])); pairs = [('see', 2), ('he', 1), ('sees', 3)]; L = [loss('ehs'.index(w[i]), 'ehs'.index(w[i + 1])) for w, k in pairs for i in range(k)]
ok([f'{x:.4f}' for x in L] == ['0.9808', '2.3026', '0.9163', '0.9808', '2.3026', '1.2040'] and f'{sum(L):.4f}' == '8.6871' and f'{sum(L)/6:.4f}' == '1.4478' == f"{D['fill']['loss']:.4f}" and f'{(sum(L)+3*loss(0,0))/9:.4f}' == '1.7328' and '1.7328' in P['pad']['out'] and '1.4478' in P['pad']['out'], 'padding'); ok(sum(map(len, D['fill']['y'])) == 9, 'fill')
# 4
rows = [P['pages']['out'].split('\n')] + D['repeats']; ok(len(rows) == 3, 'three counts')
for x in rows:
    v = [list(map(int, re.findall(r'\d+', l))) for l in x]; ok([a[1] for a in v] == [0, 0, 99, 99] and v[0][2] == 0 and abs(v[1][2] - 495) <= 5 and v[2][2] == v[3][2] == 792, 'pages')
ok(99 * 5 == 495 and 80 / 50 == 1.6 and 160 / 50 == 3.2, 'by hand'); ok(P['ahead']['out'].split('\n') == [f'{p} {2*p+1} batches made' for p in (1, 2, 4)], 'ahead'); ok(D['uneven'] == {'1': 95, '2': 95, '6': 98}, 'uneven')
b = D['busy']; ok(b['0 workers'] == 31 and b['one batch again and again'] == 80 and b['2 workers'] >= 70, 'busy'); ok(min(D['cheap']['0']) > 5 * max(D['cheap']['2']), 'cheap'); ok(D['pids'] == {'False': 6, 'True': 2} and D['turns'] == [0, 1, 2, 0, 1, 2] and D['spawn'] == [0, 495], 'workers')
# 5
ok(re.findall(r'asked (\d+)', P['copies']['out']) == ['8', '0'], 'copies'); m = D['memory']; ok(all(w[1] > .8 * m['list']['in the main process'] for w in m['list']['workers']) and all(w[1] - w[0] < 1 for w in m['tensor']['workers']), 'memory')
# 6
c = re.findall(r'own \[(.*?)\] torch \[(.*?)\]', P['crops']['out']); ok([a for a, _ in c] == ['85, 63, 51, 26'] * 4 and len({b for _, b in c}) == 4, 'crops'); w = [tuple(x) for e in D['own']['worker_init_fn'] for x in e]; ok(len(set(w)) == 4, 'repair')
d = D['draws']; col = lambda k, j: [[[r[j] for r in wk] for wk in ep] for ep in d[k]]   # rows of a worker: number, torch, NumPy, random
flat = lambda ep: json.dumps([wk[1:] for wk in ep]); ok(flat(d['manual_seed at every epoch'][0]) == flat(d['manual_seed at every epoch'][1]) and flat(d['plain'][0]) != flat(d['plain'][1]), 'manual_seed'); q = d['worker_init_fn with the worker number only']; ok([wk[1] for wk in q[0]] == [wk[1] for wk in q[1]] and q[0][0][1] != q[0][1][1], 'worker number only')
ok(D['own']['persistent'][0] == [[85, 63, 51, 26]] * 2 and D['own']['persistent'][1] == [[30, 4, 7, 1]] * 2, 'persistent')
o = D['order']; ok([[a for a, _ in o[f'shared generator, {w}']][:3] for w in '012'] == [[5, 1, 0]] * 3 and o['a generator from the number of the item, 0'] == o['a generator from the number of the item, 1'] == o['a generator from the number of the item, 2'], 'order')
for j, lib in ((1, 'torch'), (2, 'NumPy'), (3, 'random')): ok(len({tuple(wk[j]) for ep in d['plain'] for wk in ep}) == 4, lib + ' repeats'); says(' '.join(map(str, d['plain'][1][1][j])).replace(' ', ', '))
# 7
ok(8 * 64 * 2 * 8 == 8192 and round(256 * 3 * 224 * 224 * 4 / 1e6) == 154 and 16_000_000 * 4 == 64e6, 'bytes'); ok(list(K['pinned'].values()) == [False, True, False, True], 'pinned'); says('no, 0 of 5', 'In most of our tries the numbers were wrong at first', 'Cannot re-initialize CUDA in forked subprocess')
b = K['back to the CPU, wrong numbers read at once, and after waiting']; ok(sum(a > 0 for a, _ in b) >= 3 and K['the way back is pinned'], 'back')
s = D['shared']; ok([list(s[m].values()) for m in ('fork', 'spawn', 'forkserver')] == [[0, 0, 0], [8, 0, 0], [8, 0, 0]], 'shared'); ok(D['exact'] == {'restored first': 0, 'loader started first': 5, 'own generator, restored first': 5, 'own generator, loader started first': 5} and D['late'] is False, 'exact'); q = D['wrong']; ok(q['own'] == [[[85, 63, 51, 26]] * 2] * 2 and q['torch'][0] == q['torch'][1] and q['torch'][0][0] != q['torch'][0][1], 'wrong repair')
e = D['epochs']; ok(e['True'][0] == e['False'][0] and e['True'][1] != e['False'][1], 'epochs'); ok(P['crops']['out'].startswith('epoch 0 worker 0 pages [0, 1, 2, 3] own [85') and D['own']['worker_init_fn'][0][0] == [17, 19, 99, 89], 'own, same seed as crops.py'); ok(round(80 / 3) == 27 and round(m['list']['workers'][0][1]) - round(m['list']['workers'][0][0]) == 64, 'by hand')
# 8, 9
ahead = lambda w: math.ceil((3 + 2 * w) * 8 / 32) * 32 // 8; ok([ahead(0), ahead(2)] == [4, 8], 'ahead of the model'); says('7 × 8 = 56')
p = D['messages']['paragraphs']; ok(p['2 workers'] == 2 * p['0 workers'] == 3198 and p['2 workers, shared'] == 1599, 'paragraphs'); ok(P['stream']['out'].split('\n') == ['[[0, 1], [0, 1], [2, 3], [2, 3], [4, 5], [4, 5]]', '[[0, 2], [1, 3], [4], [5]]'], 'stream')
z = D['resume']; ok(z['place kept'] == {'step 25': [3.3512, 3.3512], 'all equal': True} and z['place forgotten']['step 25'] == [3.3512, 3.3282], 'resume'); ok(D['ahead_state'] == {'0': [4], '2': [8]} and P['place']['out'].endswith('True') and not D['fill']['the loader has a state_dict'], 'place')
ok(D['torch'] == K['torch'] == '2.16.0+cu132' and D['python'].startswith('3.13') and D['messages']['start method'] == 'fork', 'version'); G = K['gain']; m = lambda k, f: sorted(r[f] for r in G[k])[1]; w = K['width 1536']; import sys; sys.argv = ['']; import build_data as B
ok(m('ordinary', 'ms a round') > m('pinned', 'ms a round') and max(r['ms at the line, median'] for r in G['pinned']) < .1 and abs(G['ms of the work alone'] - 46) < 1, 'gain'); ok('PIN={o:%s,p:%s,w:%s}' % (*B.drawn_ms(), G['ms of the work alone']) in raw, 'figure of the gain')
st = round(w['2']['ms of a step: median, 5th, 95th of 100'][0]); ok(2 < 80 / st < 3 and w['2']['batches ready'] < 80 and w['3']['batches ready'] >= 98, 'smaller model'); ok(100 * 130 == 13000 and 100 * 80 == 8000 and 80 + 100 * 50 == 5080, 'seconds'); ok(4 <= r_pages / 99 <= 5, '4 or 5'); ok([round(sum(D['cheap'][k]) / 3, -3) for k in ('0', '2')] == [24000, 3000], 'cheap'); ok(2e6 * (8 + 32) == 80e6 and min(D['spawned']) > 200, 'own memory')
ok(all(v == {'way out': 5, 'start, then restore the middle': 0} for v in D['way_out'].values()), 'shuffle=True'); ok(all(max(D['tight'][k]) < 70 for k in ('38', '39')) and min(D['tight']['42']) == 99 and 80 / 2 - 38 == 2, 'a little too slow')
says('drawn here as the copy', '80 + 50 = 130 ms', 'do not use shuffle=True')
print(n, 'checks, all right')
