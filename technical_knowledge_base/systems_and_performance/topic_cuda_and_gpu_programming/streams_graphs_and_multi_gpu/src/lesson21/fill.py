"""Puts the recorded runs into the page. Without arguments: writes ../parts/50_js_qs_data.js. With files: prints them with @@OUT name@@ (real output), @@V name@@ (one value), @@FILE name@@ (a program or a piece of it),
@@ROWS name@@ (rows of a table) and @@TIME@@ filled in. Times on the page: the middle one of three program starts."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); read = lambda n: open(f'{H}/{n}').read().rstrip(); READING = 'Reading: 33 min, plus 8 in closed asides.'
n0 = lambda x: f'{round(x):,}'; n1 = lambda x: f'{x:,.1f}'; us = lambda x: n1(x) if x < 100 else n0(x)
split = lambda s: [t.strip().split('\n') for t in re.split(r'start \d+\n', s)[1:]]; starts = lambda name: split(read(f'out/{name}.txt'))
groups = lambda name: {g.split('\n', 1)[0]: split(g) for g in re.split(r'^== ', read(f'out/{name}.txt'), flags=re.M)[1:]}
mid = lambda v: sorted(v)[len(v) // 2]
def col(name, key, field=1):                                                                  # "key | a | b": the middle of the three starts
    v = [float(re.sub(r'[^\d.]', '', l.split(' | ')[field])) for s in starts(name) for l in s if l.split(' | ')[0] == key]; assert len(v) == 3, (name, key, v); return mid(v)
P, S, Q = groups('puzzle'), groups('source'), groups('pool'); N, BY = 16777216, 67108864
bad = lambda st: [int(m[1]) if (m := re.search(r': (\d+) of', l)) else 0 for l in st if l.startswith('batch')]; tm = lambda g: mid([int(re.search(r'time: (\d+)', '\n'.join(s))[1]) for s in P[g]])
B = {g: [bad(s) for s in v] for g, v in P.items()}
# ---- what the text says about the starts
assert len(B['no_wait']) == 10 and all(any(r) for r in B['no_wait']) and len({tuple(r) for r in B['no_wait']}) == 10 and sum(r[0] > 0 and not any(r[1:]) for r in B['no_wait']) == 8 and re.search('batch 5: 8.*example 3', '\n'.join(P['no_wait'][9]))
assert not any(any(r) for g in ('one_wait', 'both_waits', 'both_waits_long') for r in B[g]) and all(all(r[:6]) and not any(r[6:]) for r in B['one_wait_long']) and all('example 3' in s[0] for s in P['one_wait_long']) and all(all(r[:3]) for r in B['no_wait_long'])
w = lambda k: col('waits', k); t = lambda k: col('timeline', k); m = lambda k, f=1: col('more', k, f)
copy, k8, k20, k2 = t('copy'), *(t(f'kernel, {x} turns') for x in (8000, 20000, 2000)); assert abs(w('quiet: copy there, pinned') / copy - 1) < .01
tiny = mid([float(re.search(r'tiny (\d+)', s[1])[1]) for s in starts('more')]); res = lambda a: mid([int(re.search(r'card: ([\d,]+)', s[-1])[1].replace(',', '')) for s in Q[a]]); m1, m2 = res('agree'), res('agree record'); assert (m2 - m1) % BY == 0 and (m2 - m1) // BY == 7
assert all(all(' 0 wrong' in l for l in s[:-1]) for s in Q['agree record']) and all(sum(' 0 wrong' in l for l in s) == 1 and ' 0 wrong' in s[7] and all('example 8' in l for l in s[:7]) for s in Q['agree'])
assert all('asyncEngineCount 2' in s[0] for s in starts('more'))
ordin, c4 = w('quiet: copy there, ordinary'), w('quiet: copy there, pinned, 4096 bytes'); mh = w('quiet: cudaMallocHost, 67108864 bytes'); one, two = (lambda x: t(f'one queue, {x} turns')), (lambda x: t(f'two queues, {x} turns')); C, K = round(copy), round(k8)
A = 'cudaMemcpyAsync to the card, ordinary, %d bytes'
V = dict(w1=n0(B['no_wait'][0][0]), tiny=n0(tiny), tiny3=n0(3 * round(tiny)), dplain=n0(m('default stream between two plain streams')), dnon=n0(m('default stream between two NonBlocking streams')), busy=n0(w('the kernel')), aord=n0(w(A % BY)), apin=n1(w('cudaMemcpyAsync to the card, pinned, 67108864 bytes')),
  pinin=n0(copy), ordin=n0(ordin), gbs=f'{BY / copy / 1e3:.1f}', share=n0(100 * BY / copy / 1e3 / 31.5), far=n0(1700 / (BY / copy / 1e3)), mh=n0(mh), mhx=n0(mh / copy), a4k=n1(w(A % 4096)), a2m=n0(w(A % 2000000)), a4m=n0(w(A % 4000000)), copy=n0(copy), k8=n0(k8), k20=n0(k20), k2=n0(k2),
  h1=n0(8 * (C + K)), h2=n0(C + 8 * K), h3=n0(8 * C + round(k2)), c4k=n1(c4), t1=n0(one(8000)), t2=n0(two(8000)), tw=n0(tm('no_wait')), tb=n0(tm('both_waits')), places=str(1 + (m2 - m1) // BY), m1=f'{m1:,}', m2=f'{m2:,}', mdiff=f'{m2 - m1:,}')
full = [int(re.search(r'number (\d+),', '\n'.join(s))[1]) for s in starts('more')]; assert len(set(full)) == 1; V['full'] = n0(full[0])
V['dplainms'], V['dnonms'] = (f'{m(f"default stream between two {x} streams") / 1000:.2f}' for x in ('plain', 'NonBlocking'))
# ---- the race along the array (race.cu), PyTorch's streams and places (pool_places.py)
RC = {g.split('\n', 1)[0]: g.split('\n')[1:] for g in re.split(r'^== ', read('out/race.txt'), flags=re.M)[1:]}; nums = lambda s: [float(q) for q in s.split()]
rnd = lambda g: [[[int(q) for q in l.split('|')[1].split()], float(re.search(r'mean copy (\d+)', l)[1]), float(re.search(r'copy 3 starts (\d+)', l)[1]), float(re.search(r'kernel 1 ends (\d+)', l)[1]), nums(l.split('batch 1 ')[-1]) if '64th' in l else None] for l in RC[g] if l.startswith('round')]
r0, r3, o8, o20 = rnd('rounds 0 20'), rnd('rounds 3 20'), rnd('one 8000 5'), rnd('one 20000 5'); K64, K16, CP = (nums(RC['places'][i].split('|')[1]) for i in (0, 1, 3))
assert all(r[0][0] for r in r0) and all(r[2] < r[3] and not any(r[0]) for r in o8) and all(all(r[0][:6]) and not any(r[0][6:]) for r in o20) and max(abs(v - k * CP[-1] / 255) for k, v in enumerate(CP)) < 6
lall = sum(all(q == N for q in r[0][1:]) for r in r3); lc = sorted(r[1] for r in r3)[10]; assert lc > k8; cross = 1 - mid([r[0][0] for r in o20]) / N; share = r0[1][4][:8]
def model(d): return [sum(T + d < copy * (16 * k + 8) / 65536 for k, T in list(enumerate(K16))[64 * j:64 * j + 64]) / 64 for j in range(8)]
delay = min(range(-60, 121), key=lambda d: sum((a - b / 262144) ** 2 for a, b in zip(model(d), share)))
ev1, ev2 = (float(re.search(r'after (\d+) us$', l)[1]) for l in RC['event'][:2]); PL = read('out/places.txt'); pl = lambda k: re.search(rf'record_stream True, {k} batches \| (\d+)', PL)[1]; pt = re.findall(r'done after (\d+) us, the default stream after (\d+)', PL)[1]
assert 'main is the default stream | True' in PL and '| 1 (1 is' in PL and pl(8) == V['places'] and all(f'False, {k} batches | 1 places' in PL for k in (8, 16, 32))
t10 = B['no_wait'][9]; assert all(t10[k] == N for k in (3, 5, 6, 7)) and all(f'batch {b}:' in l and (('right' in l) or l.endswith(f'example {max(b - 2, 0)}')) for b, l in enumerate(P['no_wait'][9][:8], 1))
V.update(pts=n0(int(pt[0])), ptd=n0(int(pt[1])), w1x=n0(B['no_wait'][0][0] / 261120), s8a=n1(100 * B['no_wait'][7][0] / N), s8b=n0(B['no_wait'][7][1]), evsum=n0(round(k2) + round(k20)), gain=n0(round(k20) - C), crossh=n0(100 * C / (round(k20) - C)), tiny9=n0(9 * round(tiny)), t2x=n0(round(two(8000)) - (C + 8 * K)), dd=n1(w('cudaMemcpy on the card, 67108864 bytes')), adiff=n0(round(w(A % BY)) - round(w('the kernel'))), lead=n0(K - C), k1end=n0(C + K), c3s=n0(2 * C), c3early=n0(K - C), cross=n0(100 * cross), s3=n0(100 * t10[2] / N), s5=n0(100 * t10[4] / N), lcopy=n0(lc), lall=str(lall), ev1=n0(ev1), ev2=n0(ev2), p16=pl(16), p32=pl(32), tiny5=n0(5 * round(tiny)), nine=n0(m('streams 9')))
tr = lambda cells, on=0: f'<tr{" class=on" if on else ""}>' + ''.join(cells) + '</tr>'; n = lambda v: f'<td class="n">{v}</td>'; d = lambda v: f'<td>{v}</td>'; c = lambda v: f'<code>{v}</code>'; big = ', 67,108,864 bytes'
G = 'only gives the order'
W = [('a launch', G, 'launch of a second kernel'), (c('cudaMemcpyAsync') + ' to the card, pinned' + big, G, 'cudaMemcpyAsync to the card, pinned, 67108864 bytes'), (c('cudaMemcpyAsync') + ' back, pinned' + big, G, 'cudaMemcpyAsync back, pinned, 67108864 bytes'),
  (c('cudaMemcpy') + ' to the card, 4,096 bytes', 'waits for the stream', 'cudaMemcpy to the card, ordinary, 4096 bytes'), (c('cudaMemcpy') + ' to the card' + big, 'waits for the stream', f'cudaMemcpy to the card, ordinary, {BY} bytes'), (c('cudaMemcpy') + ' back' + big, 'waits until the copy is done', f'cudaMemcpy back, ordinary, {BY} bytes'),
  (c('cudaMalloc') + big, 'nothing about waiting', 'cudaMalloc, 67108864 bytes'), (c('cudaFree') + big, 'may wait', 'cudaFree, 67108864 bytes'), (c('cudaEventRecord'), G, 'cudaEventRecord'), (c('cudaStreamWaitEvent') + ' (section 5)', G, 'cudaStreamWaitEvent'), (c('cudaEventSynchronize'), 'waits for the event', 'cudaEventSynchronize')]
E2 = ('cudaMemcpyAsync back', 'cudaEventRecord', 'cudaStreamWaitEvent', 'cudaEventSynchronize')
SM = [('8,000 turns, right program', 'both_waits')]
last = lambda g: {re.search(r'card: (-?\d+)', '\n'.join(s))[1] for s in S[g]}; assert last('source') == {'5'} and last('source_early') == {'0'} and last('read_early') == {'-1'}, [last(g) for g in S]
ROWS = {'waits': '\n'.join(tr([d(a), d(b), n(us(w(k)))], w(k) > 5000) for a, b, k in W if not k.startswith(E2)), 'waits2': '\n'.join(tr([d(a), d(b), n(us(w(k)))], w(k) > 5000) for a, b, k in W if k.startswith(E2)), 'pin': '\n'.join(tr([d(a), n(n0(x)), n(n0(y))]) for a, x, y in (('to the card', ordin, copy), ('back to the processor', w('quiet: copy back, ordinary'), w('quiet: copy back, pinned')))),
  'over': '\n'.join(tr([n(n0(k)), n(n0(one(x))), n(n0(two(x))), n(n0(round(one(x)) - round(two(x))))], x == 8000) for k, x in ((k2, 2000), (k8, 8000), (k20, 20000))),
  'both': tr([d('no wait (the puzzle)'), d('10 of 10 starts wrong'), d('3 of 3 starts wrong')]) + '\n' + tr([d('<code>kernels</code> waits for <code>arrived</code>, <code>copies</code> waits for nothing'), d('3 of 3 starts right'), d('3 of 3 starts wrong: threes in batch 1, and batches 2 to 6 wrong in every number')], 1) + '\n' + tr([d('both waits'), d('3 of 3 starts right'), d('3 of 3 starts right')]),
  'source': tr([d('as above'), n('5'), d('right')]) + '\n' + tr([d('without the first <code>cudaEventSynchronize</code>'), n('0'), d('the processor changed the last number before the copy engine fetched it')]) + '\n' + tr([d('without the second'), n('−1'), d('the processor read before the copy back had come to the last number')]),
  'pairs': '\n'.join(tr([d(a), n(n0(m(k, 1))), n(n0(m(k, 2)))], h) for a, k, h in (('a copy to the card, a full kernel', 'a copy there and a full kernel', 1), ('a copy to the card, a copy back', 'a copy there and a copy back', 1), ('two copies to the card', 'two copies there', 0), ('two full kernels', 'two full kernels', 0), ('two small kernels', 'two kernels of one thread block', 1))),
  'many': '\n'.join(tr([n(x), n(n0(m(f'streams {x}', 1))), n(n0(m(f'streams {x}', 2)))], x == 9) for x in (1, 8, 9, 16, 32))}
src, so, po = read('two_queues.cu'), read('source.cu'), read('pool.py')
bare = lambda s: re.sub(r'(?m)(\S) +//', r'\1   //', re.sub(r'(?m)^( *)CHECK\((.*)\);(.*)$', r'\1\2;\3', '\n'.join(l for l in s.split('\n') if 'cudaGetLastError' not in l)))
ded = lambda s: re.sub(r'(?m)^  ', '', s).strip('\n'); loop = bare(ded(src[src.index('  for (int b = 0; b < batches; b++) {\n    int k'):src.index('  double time =')])); loop = re.sub(r'(cudaStreamWaitEvent\(copies.*?;)', r'\1   // is this place free again?', loop); loop = re.sub(r'(cudaStreamWaitEvent\(kernels.*?;)', r'\1   // has the batch arrived?', loop)
wrong = '\n'.join(l for l in loop.split('\n') if 'WaitEvent' not in l and 'EventRecord' not in l).replace('copies);\n\n', 'copies);\n')
FILES = {'two_queues.cu': src, 'marks': (lambda m: '\n'.join(l for l in m.split('\n') if 'done[k]' not in l).replace('arrived[2], done[2]', 'arrived[2]'))(bare(ded(src[src.index('  cudaEvent_t arrived[2]'):src.index('  work<<<n / 256, 256, 0, kernels>>>(x[0]')]))), 'pool_start': re.sub(' +#', '   #', re.search(r'main = .*\ncopies = .*', po)[0]), 'loop': loop, 'loop_wrong': wrong, 'work': src[src.index('__global__'):src.index('// the time on')].strip().replace('       // 17 - 1 = 16, 17 - 16 = 1, 17 - 1 = 16 ...', ''), 'source': bare(ded(so[so.index('  CHECK(cudaMemcpyAsync(c, h'):so.rindex('}')])),
  'pool': '\n'.join(l for l in re.search(r'for batch in batches:\n[\s\S]*?del x', po)[0].replace('if agree: ', '').split('\n') if 'if record' not in l)}
OUT = {'no_wait 1': '\n'.join(P['no_wait'][0]).replace(' us', ' us'), 'pool agree': '\n'.join(Q['agree'][0])}
def line_(k): v = [[int(x) for x in l.split(' | ')[-1].split('|')[-1].split()] for s in starts('timeline') for l in s if l.startswith(f'timeline, {k}')][1]; return [v[i:i + 4] for i in range(0, 32, 4)]
V['t2card'] = n0(line_(2)[-1][3] - line_(2)[0][0])
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read().replace('@@TIME@@', READING)
        for tag, D, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('V', V, 0), ('ROWS', ROWS, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda x: html.escape(D[x[1]], quote=False) if esc else D[x[1]], s)
        sys.stdout.write(s)
else:
    data = dict(n=N, starts=B['no_wait'], t1=line_(1), t2=line_(2), k16=K16, k64=K64, copy=C, k8=K, k20=round(k20), delay=delay, front=share, longw=o20[0][4])
    open(H + '/../parts/50_js_qs_data.js', 'w').write('// written by src/lesson21/fill.py from the recorded runs; do not edit by hand\nwindow.QSD=' + json.dumps(data, separators=(',', ':')) + ';\n'); print(V); print(ROWS); print(FILES['loop_wrong']); print(FILES['loop']); print(FILES['source']); print(FILES['pool'])
