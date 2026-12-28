"""Puts the recorded runs (out/) and the tables (tables.py) into the page. Without arguments: writes ../parts/50_js_mp_data.js. With files: prints them with @@OUT x@@ (real output), @@V x@@ (a value), @@FILE x@@ (a program or a piece of it), @@ROWS x@@, @@L n@@ (link to lesson n) and @@TIME@@ filled in.
Times: the middle one of three program starts."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
from tables import *
READING = 'Reading: 30 min, plus 18 in closed asides.'
read = lambda n: open(f'{H}/{n}').read().rstrip(); ri = lambda x: int(x + .5); n0 = lambda x: f'{ri(x):,}'; mid = lambda v: sorted(v)[len(v) // 2]
sec = lambda f: {k.split('\n')[0]: k.split('\n', 1)[1].rstrip() for k in re.split(r'^== ', read(f), flags=re.M)[1:]}
C = sec('out/cases.txt'); A = sec('out/atlas.txt'); lines = lambda k: C[k].split('\n')
# ---- the five cases
assert lines('batches')[1].endswith('halves 5 5.5 6') and lines('batches_right')[1].endswith('halves 10 10.5 11'); log = [l.replace('[CUDA][E] ', '') for l in lines('batches log') if '[CUDA]' in l]; assert len(log) == 2 and 'exceeds' in log[0]
val = lambda l: re.findall(r'\d+\.\d{5}', l); big = [l for l in lines('largest')]; assert all(len(set(val(l)[:5])) >= 3 and max(val(l)[:5]) <= '9.99999' for l in big); one = lines('largest 1'); assert all(len(set(val(l)[:5])) > 1 for l in one)
rows15 = [float(v) for l in big for v in val(l)[:5]]; assert set(val(C['largest_right'])) == {'9.99999'} and len(val(C['largest_right'])) == 18
g = {k: mid([float(x) for x in re.findall(k + r': ([\d.]+) ms', C['guard'])]) for k in ('as_written', 'every_100th', 'no_guard')}
sp = read('out/spans.txt'); tot = {a: int(b) for a, b in re.findall(r'total \| (\w+)[^|]*\| 1000 \| us (\d+)', sp)}; span = int(re.search(r'span us (\d+)', sp)[1]) / 1000; spans = [(a, float(b), float(z)) for a, b, z in re.findall(r'span \| ([^|]+?) \| ([\d.]+) \| ([\d.]+)', sp)]
sm = tot['softmax_warp_forward'] / 1000; ne = tot['vectorized_elementwise_kernel'] / 1000; any_ = tot['reduce_kernel'] / 1000; cp = tot['copy'] / 1000; fl = tot['fill'] / 1000; turn = g['as_written']; assert .9 < sm < 1 and ne + any_ > sm
mem = [int(x) for x in re.findall(r'(\d+) MB of new', C['long_text_right'])]; assert 'Tried to allocate 64.00 GiB' in C['long_text'] and 16 * 32768 ** 2 * 4 == 64 * 2 ** 30
ok = lines('halvings 5')[1]; assert ok.endswith('halved 8 times') and lines('halvings 88')[1].endswith('127 times') and 'timeout: 124' in C['halvings 100']; smi = re.search(r'smi (.*)', C['halvings 100'])[1]; assert C['halvings 5 afterwards'].endswith('halved 8 times') and 'timeout: 124' in C['barrier'] and C['no_barrier'].count('9.99999') == 18 and '(3 errors' in C['no_barrier racecheck'] and '0 errors' in C['largest initcheck']; bw = n0(float(re.search(r'smi 100 %, ([\d.]+)', C['barrier'])[1]))
# ---- the combined problem
room = {k: mid([int(x) for x in re.findall(rf'^{k}: (\d+) us, wrong: 0', C['room'], flags=re.M)]) for k in ('center_slow', 'center', 'nothing')}
def counters(name):
    b = read('out/counters.txt'); b = b[b.index(f'{name}('):]; d = {'samples': float(re.search(r'smsp__pcsamp_sample_count\s+([\d,]+)', b)[1].replace(',', ''))}; b = b[:b.index('smsp__pcsamp_sample_count')]
    for l in b.split('\n'):
        w = l.split()
        if w and '__' in w[0]: d[w[0]] = float(w[-1].replace(',', ''))
    d['SMACT'] = 100 * d['sm__cycles_active.avg'] / d['sm__cycles_elapsed.max']; return d
K1, K2 = counters('center_slow'), counters('center'); fm = {'MB': lambda x: f'{ri(x / 1e6):,} MB', '0': n0, '1': lambda x: f'{x:.1f}', 'n': n0}
W = 'sm__warps_active.avg.per_cycle_active'; assert K1[W] < 8 < 40 < K2[W]
V = dict(turn=f'{turn:.1f}', sm=f'{sm:.2f}', smshare=n0(100 * sm / turn), g100=f"{g['every_100th']:.1f}", g0=f"{g['no_guard'] + 1e-6:.1f}", rturn=n0(span), busy=f'{sm + ne + any_ + cp + fl:.2f}', bw=bw, c4mb=str(mem[1]), nothing=n0(room['nothing']), cslow=n0(room['center_slow']), center=n0(room['center']), slowshare=n0(63200 / room['center_slow']), cshare=n0(63200 / room['center']), wslow=f'{K1[W]:.1f}', wfast=f'{K2[W]:.0f}', nmet=n0(int(A['ncu --query-metrics'])))
tr = lambda cells, cl='': f'<tr{cl}>' + ''.join(cells) + '</tr>'; d = lambda v: f'<td>{v}</td>'; n = lambda v: f'<td class="n">{v}</td>'
mrow = lambda w: tr([d(w[0]), d(w[1]), d(w[2]), d(w[3]), d(L(*w[4]))]); allmap = [w for _, r in MAP for w in r]
tiny = {k: mid([int(x) for x in re.findall(rf'^{k}: (\d+) us', read('out/tiny.txt'), flags=re.M)]) for k in ('at', 'one_line', 'compiled')}; assert abs(tiny['at'] - 4856) < 50 and abs(tiny['compiled'] - 496) < 10 and abs(tiny['one_line'] - 1863) < 40, tiny       # the page quotes lesson 14; this run confirms it
V |= dict(nmap=str(len(allmap)), nker=str(len(KERNELS)), waitshare=n0(100 * K1['smsp__pcsamp_warps_issue_stalled_long_scoreboard'] / K1['samples']))
def kernel(k):
    name, size, mb, calc, ours, lib, who, les = k; by = mb / 1.70; least = max(by, 0 if calc == FEW else calc); return dict(name=name, by=by, calc=calc, least=least, share=100 * least / ours, lib=None if lib is None else 100 * least / lib)
KS = [kernel(k) for k in KERNELS]
num = lambda x: f'{x:,}' if isinstance(x, int) else f'{x:,.1f}'
ROWS = {'c3': '\n'.join(tr([d(f'<code>{a}</code>'), d(w), n(b)], h) for a, w, b, h in (('softmax_warp_forward', 'the softmax', f'{sm:.2f}', ' class="on"'), ('vectorized_elementwise_kernel', 'is it nan? one answer for each number', f'{ne:.2f}', ''), ('[CUDA memset]', 'sets a place for the answer to 0, 4 bytes', f'{fl:.2f}', ''), ('reduce_kernel', 'any of them? one answer', f'{any_:.2f}', ''), ('[CUDA memcpy Device-to-Host]', 'copies that answer to the processor, 1 byte', f'{cp:.2f}', ''))),
  'mapfew': '\n'.join(mrow(next(w for w in allmap if w[0].startswith(k))) for k in FEWMAP),
  'kernelsfew': '\n'.join(tr([d(f'<b>{SAY.get(k[0], k)[0]}</b><br><span class="small">{SAY.get(k[0], k)[1]}</span>'), n(n0(q['least'])), n(f'{k[4]:,}'), n(f'{k[5]:,}<br><span class="small">{k[6]}, {n0(q["lib"])} %</span>'), n(n0(q['share'])), d(L(k[7]))]) for k, q in zip(KERNELS, KS) if k[0] in FEWKER),
  'map': '\n'.join(f'<h3>{q}</h3>\n<div class="tw"><table class="mp-t mp-map"><thead><tr><th>You see</th><th>Look at</th><th>Likely cause</th><th>Repair</th><th>Lesson</th></tr></thead><tbody>\n' + '\n'.join(map(mrow, r)) + '\n</tbody></table></div>' for q, r in MAP), 'worth': '\n'.join(tr([d(a), n(b), n(re.sub(r' \(([^)]*)\),?', r'<br><span class="small">\1</span><br>', c_).removesuffix('<br>')), n(o), d(w + f' (lesson {L(*l)})')]) for a, b, c_, o, w, l in WORTH),
  'kernels': '\n'.join(tr([d(f'<b>{k[0]}</b><br><span class="small">{k[1]}</span>'), n(n0(q['by'])), n(k[3] if k[3] == FEW else (n0(k[3]) if k[3] > 99 else str(k[3]))), n(f'{k[4]:,}'), n('not measured' if k[5] is None else f'{k[5]:,}' + f'<br><span class="small">{k[6]}, {n0(q["lib"])} %</span>'), n(n0(q['share'])), d(L(k[7]))]) for k, q in zip(KERNELS, KS)),
  'tools': '\n'.join(tr([d(a), d(b), d(m + f' (lesson{"s" if len(l) > 1 else ""} {L(*l)})'), d(p)]) for a, b, m, p, l in TOOLS), 'train': '\n'.join(tr([d(a), n(f'{b:,}')], ' class="on"' if h else '') for a, b, h in TRAIN), 'open': '\n'.join(f'<li>{a} (Lesson {L(*l)})</li>' for a, l in OPEN),
  'a_card': '\n'.join(tr([d(a), n(b), d(L(l))]) for a, b, l in CARD), 'a_count': '\n'.join(tr([d(f'<code>{a}</code>' if '__' in a else 'SMs active'), d(b), n(fm[f](K1[a])), n(fm[f](K2[a]))]) for a, b, f in COUNT),
  'room': '\n'.join(tr([d(a), n(b)]) for a, b in (('bytes read from device memory', fm['MB'](K1['dram__bytes_op_read.sum'])), ('how busy the memory was', n0(K1['dram__throughput.avg.pct_of_peak_sustained_elapsed']) + ' %'), ('lanes that work in each instruction', '32 of 32'), ('samples in which a warp waits for a read from memory', V['waitshare'] + ' %'), ('chances to start an instruction that were used', n0(K1['smsp__issue_active.avg.pct_of_peak_sustained_active']) + ' %'), ('warps on each SM', f'{K1[W]:.1f} of 48')))}
ROWS |= {k: '\n'.join(tr([d(a), d(b), d(L(*l))]) for a, b, l in r) for k, r in ATLAS.items()}
src = {f: read(f) for f in ('batches.cu', 'batches_right.cu', 'largest.cu', 'largest_right.cu', 'halvings.cu', 'halvings_right.cu', 'guard.py', 'long_text.py', 'long_text_right.py', 'room.cu', 'tiny.py')}; cut = lambda s, a, b: s[s.index(a):s.index(b)].rstrip(); ded = lambda s, k: re.sub(rf'(?m)^ {{{k}}}', '', s)
PIECE_OF = {'c1': 'batches.cu', 'c1_right': 'batches_right.cu', 'c2': 'largest.cu', 'c2_right': 'largest_right.cu', 'c3': 'guard.py', 'c3_right': 'guard.py', 'c4': 'long_text.py', 'c4_right': 'long_text_right.py', 'c5': 'halvings.cu', 'c5_right': 'halvings_right.cu', 'c5_check': 'halvings_right.cu', 'tiny': 'tiny.py'}
ker = lambda f, name: (lambda s: s[:s.index('\n}') + 2])(src[f][src[f].index(f'__global__ void {name}('):]); short = lambda s: re.sub(r' {3,}//.*', '', s)
PIECES = {'tiny': 'def one_line(a, b):\n    return (a.unsqueeze(3) * b.unsqueeze(1)).sum(2)', 'c1': ker('batches.cu', 'half_of') + '\n\nint length = batch * 1024;\n...\nhalf_of<<<texts, length>>>(cx, cy);\ncudaMemcpy(y, cy, most * sizeof(float), cudaMemcpyDeviceToHost);', 'c1_right': 'half_of<<<texts * length / 256, 256>>>(cx, cy);\nCHECK(cudaGetLastError());',
  'c2': ker('largest.cu', 'largest'), 'c2_right': short(ker('largest_right.cu', 'largest')), 'c3_right': 'if turn % 100 == 99 and y.isnan().any():', 'c4_right': 'y = F.scaled_dot_product_attention(q, k, v, is_causal=True)', 'c5': ker('halvings.cu', 'halvings'),
  'c5_right': 'while (v > 1 && k < 200) { v = v * 0.5f; k++; }\ntimes[i] = k < 200 ? k : -1;', 'c5_check': ded(cut(src['halvings_right.cu'], '  int strange', '  float *cx'), 2)}
FILES = dict(src) | PIECES | {'c3': ded(cut(src['guard.py'], '    for turn', '            print("nan in turn'), 4) + '\n        print("nan in turn", turn)', 'c4': ded(cut(src['long_text.py'], '    scores = ', '    print(places'), 4), 'room': cut(src['room.cu'], '__global__ void center_slow', '__global__ void center(')}
for k, f in PIECE_OF.items():                                                                # every line of a piece stands in its program, in this order
    i = 0; assert len(FILES[k]) > 30, k
    for l in FILES[k].split('\n'):
        if l.strip() not in ('', '...'): i = src[f].index(l.strip(), i) + 1
oom = re.search(r'torch.*', C['long_text'])[0]
OUT = {'c1_line': lines('batches')[1], 'c2_line': '  '.join(val(big[0])[:5]), 'c3_line': f'as_written: {turn:.2f} ms', 'c4_line': cut(oom, 'torch', ' GPU 0') , 'c3ms': f'{turn:.2f}', 'c1': C['batches'], 'c1_log': '\n'.join(log), 'c2': '\n'.join(big), 'c2_one': '\n'.join(one), 'c2_right': '9.99999', 'c3': f'as_written: {turn:.2f} ms', 'c4': cut(oom, 'torch', ' If reserved'), 'c5_ok': ok, 'c5_smi': smi, 'c5_line': lines('halvings_right 100')[0], 'room_slow': f"center_slow: {room['center_slow']} us, wrong: 0",
  'ncu': 'ncu --print-units base --metrics \\\n' + read('counters.txt').replace(',\n', ',\\\n') + ' \\\n./room once'}
if len(sys.argv) > 1:
    for f in sys.argv[1:]:
        s = open(f).read().replace('@@TIME@@', READING)
        for tag, D, esc in (('OUT', OUT, 1), ('FILE', FILES, 1), ('ROWS', ROWS, 0), ('V', V, 0)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda x: html.escape(D[x[1]], quote=False) if esc else D[x[1]], s)
        sys.stdout.write(re.sub(r'@@L (\d+)@@', lambda x: '{{lesson %s|n:%s}}' % (x[1], IDS[int(x[1])]), s))
else:
    data = dict(spans=[[{'softmax_warp_forward': 'softmax', 'vectorized_elementwise_kernel': 'nan?', 'fill 4': 'fill', 'reduce_kernel': 'any?'}.get(a, 'copy'), b, z] for a, b, z in spans if z < 2.02 * spans[5][1]], turn=turn, g100=g['every_100th'], g0=g['no_guard'], sm=round(sm, 2), kernels=[[SAY.get(q['name'], (q['name'],))[0], round(q['share'], 1), None if q['lib'] is None else round(q['lib'], 1)] for k, q in zip(KERNELS, KS) if k[0] in FEWKER], train=[3635, 2166, 2259], large=[2822, 710, 570])
    open(H + '/../parts/50_js_mp_data.js', 'w').write('// written by src/lesson24/fill.py from the recorded runs; do not edit by hand\nwindow.MPD=' + json.dumps(data, separators=(',', ':')) + ';\n'); print(V, data)
