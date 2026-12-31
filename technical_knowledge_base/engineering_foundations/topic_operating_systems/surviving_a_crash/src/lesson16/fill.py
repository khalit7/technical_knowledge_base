"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_kp_data.js. With files: prints them with @@V name@@ (a value, table rows or part of an output) and @@FILE name@@ (a program of this folder) filled in. Every row asserts that all repetitions agree."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); W = H + '/../../../src/world'
R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip(); E = lambda s: html.escape(s, quote=False); mid = lambda v: sorted(v)[len(v) // 2]; num = lambda n: f'{n:,}'
row = lambda *c: '<tr>' + ''.join(f'<td>{x}</td>' for x in c) + '</tr>'
DRAFT = os.environ.get('DRAFT')
def one(v, n=3): assert DRAFT or len(v) == n and len(set(v)) == 1, v; return v[0]
def say(found):
    """'ckpt: 1,000,000 bytes new!; ckpt.tmp: 0 bytes' -> {'ckpt': 'new, whole', 'ckpt.tmp': '0 bytes'}"""
    d = {}
    for part in found.split('; '):
        m = re.match(r'(ckpt(?:\.tmp)?): ([\d,]+) bytes ?(.*)', part)
        if m: d[m[1]] = {'1,000,000 old!': 'old, whole', '1,000,000 new!': 'new, whole'}.get(f'{m[2]} {m[3]}'.strip(), f'{m[2]} bytes')
    return d
C = R('crashes'); pz = {}
for old, s, found, fsck in re.findall(r'PUZZLE old file: (\w+), cut (\d) s after \'saved\': FOUND ([^|]*)\|(e2fsck exit \d+)', C): pz.setdefault((old, s), []).append((say(found).get('ckpt', 'no file'), fsck))
puzzle = {k: one(v)[0] for k, v in pz.items()}; assert all(x[1] == 'e2fsck exit 0' for v in pz.values() for x in v); cuts = sum(map(len, pz.values()))
th = {}
for how, crash, v in re.findall(r'THREE (\w+), (\w+): (\w+)', C): th.setdefault((how, crash), []).append(v)
three = {k: one(v) for k, v in th.items()}; T3 = lambda h, c: '?' if DRAFT and (h, c) not in three else 'no file' if three[h, c] == 'missing' else f'{num(int(three[h, c]))} bytes'
cost = {}
for blk in re.split(r'-- ', R('cost'))[1:]:
    where = blk.split('\n')[0]
    for what, t, w, f, b in re.findall(r'^(.+?): ([\d.]+) s, writes (\d+), flushes (\d+), bytes ([\d,]+)', blk, re.M): cost.setdefault((where, what), []).append((float(t), int(w), int(f), int(b.replace(',', ''))))
med = lambda what, i: mid([x[i] for x in cost['practice disk', what]]); assert len(cost['practice disk', '10 MB, write and fsync']) == 9
pc = [int(re.search(r'fsync [\d,]+ ([\d,]+)', l)[1].replace(',', '')) for l in R('pcsync').split('\n')]; assert len(pc) == 3; pcs = round(mid(pc) / 1e6, 4)
st = {}
for way, wait, opt, step, what, found in re.findall(r'^(\S+) +wait (\S+) +(\S+) +cut after (\d) (.*?) +-> (.*)$', R('steps'), re.M): st.setdefault((way, wait, opt, int(step)), []).append(tuple(sorted(say(found).items())))
st = {k: dict(one(v)) for k, v in st.items()}; S = lambda way, wait, step, opt='defaults', f='ckpt': (st.get((way, wait, opt, step), {}) if DRAFT else st[way, wait, opt, step]).get(f, 'nothing')
beside = [v for k, v in st.items() if k[0] == 'beside' and k[2] == 'defaults']; assert DRAFT or all(v['ckpt'] in ('old, whole', 'new, whole') for v in beside); n_beside = 3 * len(beside)
helped = re.findall('later: FOUND ckpt: 1,000,000 bytes (zeros|new!)', R('help')); zeros = helped.count('zeros'); assert DRAFT or len(helped) == 10
big = {}
for w, f in re.findall(r'cut (\d+) s after the rename: FOUND 60,000,000 bytes, in pages: (.*)$', R('big'), re.M): big.setdefault(w, []).append(f)
assert set(big['2']) == {'14,649 old!'} and set(big['16']) == {'14,649 new!'} and all(len(v) == 3 for v in big.values())
zeros_at_end = sorted((60_000_000 - int(re.fullmatch(r'([\d,]+) new!, [\d,]+ zeros', f)[1].replace(',', '')) * 4096) / 1e6 for f in big['8'])
bk = {}
for w, t, n, f in re.findall(r'^(wait|no copy|copy): slowest step ([\d.]+) s, steps finished during the save: (\d+)\n +numbers in the file: (.*)$', R('background'), re.M): bk.setdefault(w, []).append((float(t), int(n), f))
bk = {k: (mid([x[0] for x in v]), mid([x[1] for x in v]), one([x[2] for x in v])) for k, v in bk.items()}
steps = lambda f: 'all from step 100' if f == '[100.0]' else 'from steps 100 and 101' if f == '[100.0, 101.0]' else 1 / 0
box = R('in_box'); part = lambda a, b: box[box.index(a) + len(a):box.index(b)].strip()
fails = [x.split('\n', 2)[2].strip() for x in R('failing').split('START ')[1:]]
half = open(W + '/runs/b4_half_a_checkpoint.txt').read(); assert "{'ckpt.pt': 3001472}" in half and 'old checkpoint: 10003221' in half
src = open(H + '/background.py').read(); code = src[src.index('            if running:\n'):src.index('    slowest = max')].rstrip(); code = '\n'.join(l[12:] for l in code.split('\n')).replace("layers if way == 'no copy' else ", '')
V = {'puzzle rows': '\n'.join(row('no file' if o == 'no' else 'an old checkpoint, 1,000,000 bytes', f'{s} s after "saved"', {'no file': '<b>no file</b>', '0 bytes': 'the file is there, with <b>0 bytes</b>', 'old, whole': 'the <b>old</b> one, whole', 'new, whole': 'the new one, whole'}[puzzle[o, s]]) for o in ('no', 'yes') for s in '18'),
     'three rows': '\n'.join(row(f'<code>{n}</code>', *[T3(h, c) for c in ('kill', 'panic', 'power')]) for h, n in (('write', 'f.write'), ('flush', 'f.flush'), ('fsync', 'os.fsync'))),
     'big rows': row('<code>write</code> only', f"{med('10 MB, write only', 0):.3f} s", num(med('10 MB, write only', 3))) + '\n' + row('<code>write</code>, then <code>fsync</code>', f"{med('10 MB, write and fsync', 0):.2f} s", num(med('10 MB, write and fsync', 3))),
     'log rows': row('<code>fsync</code> after each line', f"about {med('100 lines, fsync after each', 1)}", med('100 lines, fsync after each', 2)) + '\n' + row('one <code>fsync</code> at the end', med('100 lines, one fsync', 1), med('100 lines, one fsync', 2)),
     'pc ms': f'{pcs * 1000:.1f}', 'pc s': f'{pcs:.4f}', 'pc rate': f'{round(1 / pcs, -1):.0f}', 'pc 50': f'{50 * pcs:.2f}',
     'place rows': '\n'.join(row(n, S('in-place', '0.2', i), S('in-place', '8', i)) for i, n in ((1, '<code>open</code>'), (2, 'the first half is written'), (3, 'the second half is written'), (4, '<code>fsync</code>'))),
     'beside rows': '\n'.join(row(n, S('beside', '0.2', i), S('beside', '8', i), ('ckpt.tmp: ' + S('beside', '8', i, f='ckpt.tmp')).replace('ckpt.tmp: nothing', 'nothing')) for i, n in ((1, 'open <code>ckpt.tmp</code>'), (2, 'first half written'), (3, 'second half written'), (4, '<code>fsync</code> of the file'), (5, '<code>rename</code>'), (6, '<code>fsync</code> of the folder'))),
     'beside cuts': str(n_beside), 'rescue rows': '\n'.join([row('1 MB; 8 s after the <code>rename</code>', S('no-file-fsync', '8', 5), '3 of 3'), row('<b>60 MB</b>; 8 s after the <code>rename</code>', f'<b>right length; the last {zeros_at_end[0]:.0f} to {zeros_at_end[-1]:.0f} MB are zeros</b>', '3 of 3'), row('1 MB; 0.2 s after an <code>fsync</code> of the folder', '<b>right length, all zeros</b>', f'{zeros} of {len(helped)}'), row('1 MB; 8 s after the <code>rename</code>, with <code>noauto_da_alloc</code>', '<b>' + S('no-file-fsync', '8', 5, 'noauto_da_alloc') + '</b>', '3 of 3')]),
     'folder rows': row('cut 0.2 s after the <code>rename</code>', '<b>' + S('no-folder-fsync', '0.2', 5) + '</b>') + '\n' + row('cut 8 s after it', S('no-folder-fsync', '8', 5)),
     'zip error': E(re.search(r'over the old one.*?(RuntimeError: .*?central directory)\.', half, re.S)[1]) + '. ...', 'clean': f'neither here nor after the other {cuts - 1} cuts of the puzzle', 'failing': E(one(fails)), 'torch fsyncs': re.search(r'syncfs: (\d+)', box)[1],
     'keep two': E('$ python3 keep_two.py\n' + part('== keep_two', '== flip')), 'back code': E(code),
     'back rows': '\n'.join(row(n, f'{bk[k][0]:.3f} s', bk[k][1] or 'none', ('<b>' + steps(bk[k][2]) + '</b>') if k == 'no copy' else steps(bk[k][2])) for k, n in (('wait', 'the training waits'), ('no copy', 'second thread, no copy'), ('copy', 'second thread, from a copy')))}
assert 'one bit changed in the middle: loads, 1 number differs' in box and 'Invalid cross-device link' in box
FILES = {n: open(f'{H}/{n}').read().rstrip() for n in ('save.py', 'three.py', 'safe_save.py', 'again.py', 'job_save.py')}
if len(sys.argv) > 1:
    for p in sys.argv[1:]:
        x = open(p).read(); x = re.sub(r'@@FILE ([^@]+)@@', lambda m: E(FILES[m[1]]), x); x = re.sub(r'@@V ([^@]+)@@', lambda m: str(V[m[1]]), x); sys.stdout.write(x)
else:
    N = json.load(open(W + '/numbers.json'))['by_hand (the small machine)']['lesson 16']
    data = dict(puzzle=[[k[0], int(k[1]), v] for k, v in puzzle.items()], small=N, big=[med('10 MB, write only', 0), med('10 MB, write and fsync', 0)], log=[med('100 lines, fsync after each', 2), med('100 lines, one fsync', 2)], back={k: v[:2] for k, v in bk.items()})
    open(H + '/../parts/40_js_kp_data.js', 'w').write("// written by src/lesson16/fill.py from the recorded runs and the course's small machine; do not edit by hand\nwindow.KPD=" + json.dumps(data, separators=(',', ':')) + ';\n')
