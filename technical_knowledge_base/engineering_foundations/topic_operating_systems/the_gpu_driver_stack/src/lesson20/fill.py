"""Puts the recorded runs into the page. Without arguments: writes ../parts/40_js_gd_data.js. With files: prints them with @@OUT name@@ (real output, as text) and @@V name@@ (a value) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.realpath(__file__)); R = lambda n: open(f'{H}/out/{n}.txt').read().rstrip()
ver = dict(re.split(r'\s{2,}', l, maxsplit=1) for l in R('versions').split('\n')); half = R('half').split('\n'); smi = R('smi').split('\n')[1]
raw = open(H + '/../raw/cuda.txt').read(); case = lambda n: raw.split(f'### {n}', 1)[1].split('\n', 1)[1].split('\n###')[0]
err35 = next(l for l in case('case 1: ').split('\n') if l.startswith('cudaGetDeviceCount')); assert 'driver version 0' in case('case 1: ') and '-> 100 cudaErrorNoDevice' in case('case 3: ') and 'driver version 13040' in case('case 3: ')
xid = R('xid').split('\n'); cnt = {int(a): int(b) for b, a in (l.split() for l in R('xid_counts').split('\n')[1:])}
st = [R(f'stuck{i}') for i in (1, 2, 3)]; assert st[0] == st[1] == st[2]
def table(t):                                               # shorter words for the narrow column, same content
    o = []
    for l in t.split('\n'):
        if l.startswith('GUEST'): continue
        if '|' in l:
            c = [x.strip() for x in l.split('|')]; c = [re.sub(r' \((sleeping|disk sleep)\)', '', x).replace('KILL waiting to be noticed: ', 'KILL noted: ') for x in c]
            l = f'{c[0]:17}' + (f'{c[1]:2} {c[2]:18} {c[3]}' if len(c) > 2 else c[1])
        o.append(l.replace('== ', '').rstrip())
    return '\n'.join(o)
V = {'torch': ver['PyTorch'], 'rt': ver['made for CUDA'], 'nvcc': ver['compiler nvcc'], 'drv': ver['kernel module'], 'lib': ver['libcuda.so.1 is'], 'n0': ver['/dev/nvidia0'], 'n1': ver['/dev/nvidia1'], 'nctl': ver['/dev/nvidiactl'], 'nuvm': ver['/dev/nvidia-uvm'],
     'l1000': '{:,.0f}'.format(float(re.search(r'([\d.]+) µs', R('launch'))[1])), 'launches': re.search(r'GPT: (\d+)', R('launch'))[1], 'dmesg': half[-1].split(': ', 1)[1],
     'nxid': sum(cnt.values()), 'n13': cnt[13], 'n31': cnt[31], 'n43': cnt[43]}
def calls(i):                                               # ioctl calls of the main thread in each phase of a run on the card
    return {l.split()[0]: int((re.search(r'\bioctl (\d+)', l) or [0, 0])[1]) for l in R(f'card_calls{i}').split('\n')}, {l.split()[0] for l in R(f'card_calls{i}').split('\n') if int(re.search(r'main thread +(\d+)', l)[1])}
runs = [calls(i) for i in (1, 2, 3)]; assert all(r[0][p] == runs[0][0][p] for r in runs for p in ('first_contact', 'first_launch', 'grow_20')) and not any(p.startswith(('launch', 'wait', 'same')) for r in runs for p in r[1])
V.update(c_first=runs[0][0]['first_contact'], c_grow=runs[0][0]['grow_20'], c_launch1=runs[0][0]['first_launch'], c_n='{:,}'.format(2 * (10 + 1000 + 10000)), c_torch=re.search(r'torch ([\d.]+)', R('card_times1'))[1].rstrip('.'))
assert ver['libcuda.so.1 is'].endswith(ver['kernel module']) and ver['kernel module'] in smi and 'CUDA Version: 13.1' in smi and set(cnt) == {8, 13, 31, 43} and cnt[8] == 1
OUT = {'err35': re.sub(r' +-> 35 ', ' -> 35 ', err35).replace(': CUDA', ':\n   CUDA'), 'smi': re.sub(r' {3,}', '   ', smi.strip('| ')), 'half': '\n'.join(half[:6]).replace('file: No such', 'file:\n   No such'), 'f02': xid[1].replace(', waiting', ',\n   waiting').replace(', "an', ',\n   "an'), 'xid': xid[2].split(', intr')[0].replace('NVRM: Xid', '\n  NVRM: Xid').replace(', pid', ',\n  pid') + ' ... MMU Fault: ...\n  faulted @ 0x0_00000000 ...', 'stuck': table(st[0])}
OUT['xid'] = re.sub(r' +\n', '\n', OUT['xid'])
if len(sys.argv) > 1:
    esc = lambda s: html.escape(s, quote=False)
    for p in sys.argv[1:]:
        s = open(p).read()
        for tag, d in (('OUT', OUT), ('V', V)): s = re.sub('@@' + tag + r' ([^@]+)@@', lambda q: esc(str(d[q[1]])), s)
        sys.stdout.write(s)
else:
    open(H + '/../parts/40_js_gd_data.js', 'w').write('// written by src/lesson20/fill.py from the recorded runs; do not edit by hand\nwindow.GDD=' + json.dumps(dict(torch=V['torch'], rt=V['rt'], nvcc=V['nvcc'], drv=V['drv'], smi=re.search(r'CUDA Version: ([\d.]+)', smi)[1]), separators=(',', ':')) + ';\n')
    if 'show' in os.environ: [print(k, '=', v) for k, v in V.items()]; [print('--', a, c, sep='\n') for a, c in OUT.items()]
