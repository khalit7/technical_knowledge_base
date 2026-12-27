"""Collects numbers.json: by_hand.py, the limits of kit.h, and what runs/ says: every time (median of up to three program starts, with the spread), answers, counters, failures. Run after the stages."""
import glob, json, os, re, statistics
import by_hand
H = os.path.dirname(os.path.realpath(__file__)); rd = lambda f: open(f).read() if os.path.exists(f) else ''
kit = rd(H + '/kit.h'); LIMIT = {n: float(re.search(rf'\b{n} = ([\d.e]+)', kit)[1]) for n in ('MEMORY', 'L2', 'L2_HOLDS', 'CALCULATIONS')}
num = lambda s: float(s) if '.' in s or 'e' in s else int(s)
stages, share = {}, []
for f in sorted(glob.glob(H + '/runs/s*.txt')):
    name = os.path.basename(f)[:-4]
    if '.' in name: continue
    t, again = rd(f), rd(f[:-4] + '.again.txt'); out = {'times, µs': {}, 'answers, largest difference': {}, 'limits': []}
    starts = [t] + re.split(r'^start \d$', again, flags=re.M)[1:]; T = {}
    for s in starts:
        for m in re.finditer(r'^time \| (.*?) +\| +([\d.]+) µs(?: \| limit +([\d.]+) µs \((.*?)\) \| +([\d.]+) %)?', s, re.M): T.setdefault(m[1], []).append((float(m[2]), m[3], m[4]))
    for k, v in T.items():
        us = statistics.median(x[0] for x in v); e = {'median': us, 'starts': [x[0] for x in v]}
        if v[0][1]: e.update({'limit': float(v[0][1]), 'by': v[0][2], 'share, %': round(100 * float(v[0][1]) / us, 1)}); share.append([name, k, us, float(v[0][1]), v[0][2], e['share, %']])
        out['times, µs'][k] = e
    for m in re.finditer(r'^answer \| (.*?) \| largest difference (\S+) \| against (.*)$', t, re.M): out['answers, largest difference'].setdefault(m[1], []).append([num(m[2]), m[3]])
    out['limits'] = re.findall(r'^limit \| (.*)$', t, re.M)
    c = rd(f[:-4] + '.count.txt'); C = []
    for m in re.finditer(r'^count \| (.*?) \| (.*?) \| (.*)$', c, re.M):
        row = [m[1], m[2], m[3].split(' | ')]
        if row not in C: C.append(row)
    if C: out['counters, one launch each'] = C
    stages[name] = {k: v for k, v in out.items() if v}
fails = {os.path.basename(f)[:-4]: [l for l in rd(f).splitlines()[3:] if l.strip()] for f in sorted(glob.glob(H + '/runs/f*.txt'))}
size = by_hand.sizes()
for v in size['operations'].values():                          # the least time that the card needs for it, by bytes (from the L2 cache: all of them fit) and by calculations
    v['least µs by bytes'] = round(v['bytes'] / LIMIT['L2'] * 1e6, 3)
    if 'multiplications' in v: v['least µs by calculations'] = round(2 * v['multiplications'] / LIMIT['CALCULATIONS'] * 1e6, 3)
size['least µs for all multiplications of a training step (32-bit lanes)'] = round(2 * size['multiplications in a training step'] / LIMIT['CALCULATIONS'] * 1e6, 1)
size['least µs for all multiplications of a written token'] = round(2 * size['multiplications for one written token (one window, no memory of earlier ones)'] / LIMIT['CALCULATIONS'] * 1e6, 2)
lim = {'device memory, bytes per second': LIMIT['MEMORY'], 'L2 cache, bytes per second': LIMIT['L2'], 'an array set fits into L2 below, bytes': LIMIT['L2_HOLDS'], 'calculations per second, 32-bit lanes': LIMIT['CALCULATIONS'], 'calculations per byte where both limits meet': round(LIMIT['CALCULATIONS'] / LIMIT['MEMORY'], 1), 'the same per number that is read and written (8 bytes)': round(8 * LIMIT['CALCULATIONS'] / LIMIT['MEMORY'])}

# ---- the tables of README.md, between <!--NAME--> and <!--/NAME-->
nice = lambda v: f'{v:,.0f}' if v >= 100 else f'{v:.1f}' if v >= 10 else f'{v:.2f}'
def put(name, text):
    p = H + '/README.md'; t = open(p).read(); a, b = f'<!--{name}-->', f'<!--/{name}-->'; assert a in t, name; open(p, 'w').write(t[:t.index(a) + len(a)] + '\n' + text.strip() + '\n' + t[t.index(b):])
rows = ['| Stage | What | Time, µs | Least time, µs | Set by | Share of the limit |', '|---|---|---|---|---|---|']
for st, v in stages.items():
    for k, e in v.get('times, µs', {}).items(): rows.append(f"| {st.split('_')[0][1:].lstrip('0') or '0'} | {k} | {nice(e['median'])} | {nice(e['limit']) if 'limit' in e else ''} | {e.get('by', '')} | {str(e['share, %']) + ' %' if 'share, %' in e else ''} |")
put('TABLE', '\n'.join(rows))
rows = ['| Operation | Shape | Runs forward | Bytes, once | Multiplications, once | Least time by bytes, µs | by calculations, µs |', '|---|---|---|---|---|---|---|']
for k, v in size['operations'].items(): rows.append(f"| {k} | {v['shape']} | {v['runs forward']} | {v['bytes']:,} | {v.get('multiplications', ''):,} | {v['least µs by bytes']} | {v.get('least µs by calculations', '')} |" if 'multiplications' in v else f"| {k} | {v['shape']} | {v['runs forward']} | {v['bytes']:,} | | {v['least µs by bytes']} | |")
put('SIZES', '\n'.join(rows))

# ---- the memories of the drawings, from the runs
m = rd(H + '/runs/s07_memory_levels.txt'); q = re.search(r'the card says: (\d+) SMs, (\d+) threads and (\d+) registers of 4 bytes per SM, (\d+) bytes of shared memory per SM, (\d+) per thread block at most, L2 cache (\d+) bytes, device memory (\d+)', m)
if q:
    sm, th, regs, ssm, sbl, l2, dev = map(int, q.groups()); wait = {int(a): int(b) for a, b in re.findall(r'walking over (\d+) bytes \| (\d+) cycles', m)}; sh = re.search(r'one read, shared memory \| (\d+) cycles', m)[1]
    speed = lambda f, w: float(re.search(w + r'.*?\| ([\d.]+)(?: thousand)? GB per second', rd(f'{H}/runs/{f}.txt'))[1]); tb = lambda v: f'{v:,.0f} TB per second' if v >= 100 else f'{v:.1f} TB per second'
    pin = stages['s21_overlap']['times, µs']['one copy, pinned memory']['median']; far = wait[1 << 30]
    MEM = [dict(key='registers', name='registers', who='one thread', size=f'{regs * 4:,} bytes per SM', wait='no waiting', speed='as fast as the calculation'),
           dict(key='shared', name='shared memory', who='one thread block', size=f'at most {sbl:,} bytes per thread block (__shared__ arrays: 49,152)', wait=f'{sh} cycles', speed=tb(speed('s07_memory_levels', 'shared memory, all'))),
           dict(key='l1', name='L1 cache', who='one SM', size='more than 65,536 bytes per SM (walked)', wait=f'{wait[32768]} cycles', speed=tb(speed('s07_memory_levels', 'L1 cache, all'))),
           dict(key='l2', name='L2 cache', who='the whole card', size=f'{l2:,} bytes', wait=f'{wait[8 << 20]} cycles', speed=tb(speed('s06_limits', 'in the L2 cache, 32 times.*?µs ') / 1e3)),
           dict(key='device', name='device memory', who='the whole card', size=f'{dev / 1e9:.1f} billion bytes', wait=f'{far} cycles', speed=f"{speed('s06_limits', 'from device memory.*?µs ') / 1e3:.2f} TB per second"),
           dict(key='host', name='the processor\u2019s memory', who='the processor', size='outside the card', wait='', speed=f'{67108864 / pin / 1e6:.3f} TB per second (copy)', far=True)]
    p = H + '/world_draw.js'; t = open(p).read(); a, b = t.index('/*MEM*/') + 7, t.index('/*ENDMEM*/'); open(p, 'w').write(t[:a] + json.dumps(MEM, ensure_ascii=False, separators=(',', ':')) + t[b:]); lim['memories'] = MEM
json.dump({'about': "Canonical numbers of the CUDA course's world. Written by build_numbers.py; quote from here. One RTX 5090 (card 0). A time is the median of 21 launches in each program start, then the median of the starts.", 'limits': lim, 'by_hand': by_hand.facts(), 'sizes': size, 'stages': stages, 'failures': fails}, open(H + '/numbers.json', 'w'), indent=1, ensure_ascii=False)
t = open(H + '/numbers.json').read(); open(H + '/numbers.json', 'w').write(re.sub(r'\[[^\[\]{}]*\]', lambda m: re.sub(r'\s*\n\s*', ' ', m[0]).replace('[ ', '[').replace(' ]', ']'), t))
print(os.path.getsize(H + '/numbers.json'), 'bytes')
