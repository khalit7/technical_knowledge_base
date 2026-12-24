"""Called by build.sh: prints the given part files with the programs and their recorded output filled in. A name that was not recorded stops the build.
@@CODE f@@ the program code/f.py; @@OUT f@@ its output (the last recorded run); @@ERR late@@ the whole error, the card's 8 equal lines as one; @@TB blocking@@ only the traceback; @@TBCPU@@ the same program on the CPU;
@@ERRL pieces@@ the last line of the error; @@CPUT@@ timing.py on the CPU; @@T@@ the reading time."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/card.json')); C = json.load(open(H + '/cpu.json'))
e = lambda s: html.escape(s, quote=False)
def code(n): return re.sub(r'(?m)(#.*)$', r'<span class="c">\1</span>', e(open(f'{H}/code/{n}.py').read().rstrip('\n')))
def out(n):
    for part in ('programs', 'memory'):
        if n in D[part]: r = D[part][n]; r = r[-1] if isinstance(r, list) else r; return e(r['out'] if isinstance(r, dict) else r)
    return e(D['late']['as usual']['out'])
def tb(s, last): i = s.index('Traceback'); j = s.index(last, i); k = s.find('\n', j); return s[i:k if k > 0 else None]
def err(_):
    s = D['late']['as usual']['err']; L = [l for l in s.split('\n') if l.startswith('IndexKernelUtils')]; assert len(L) == 8
    return e(L[0] + '\n(7 more lines like it)\n' + tb(s, 'CUDA_LAUNCH_BLOCKING') + '\n...')
def copies(_):
    R = D['copies']; q = lambda v: f'{v:.3f}' if v < 1 else f'{v:.1f}'
    return '\n'.join(f'<tr><td>{n}</td>' + ''.join(f"<td class=\"n\">{q(R[k][w]['python is back'][0])} / {q(R[k][w]['copy is done'][0])}</td>" for w in ('ordinary, non_blocking=False', 'ordinary, non_blocking=True', 'pinned, non_blocking=False', 'pinned, non_blocking=True')) + f"<td class=\"n\">{q(R[k]['pin_memory() itself'][0])}</td></tr>" for n, k in (('4 kB', 'small GPT, x'), ('1 MB', '1 MB'), ('64 MB', '64 MB'), ('154 MB', '256 pictures')))


FILL = {'COPIES': copies, 'CODE': code, 'OUT': out, 'ERR': err, 'TB': lambda k: e(tb(D['late'][k]['err'], 'torch.AcceleratorError')), 'TBCPU': lambda _: e(tb(C['late']['err'], 'IndexError').replace('<string>', 'late.py')),
        'ERRL': lambda n: e(D['memory'][n]['err'].split('\n')[-1]), 'CPUT': lambda _: ' and '.join('{} ms ({} to {})'.format(*re.findall(r'\d+\.\d\d', l)) for l in C['use_timing']['out'].split('\n')), 'T': lambda _: open(H + '/time.txt').read().strip()}
for f in sys.argv[1:]:
    sys.stdout.write(re.sub(r'@@([A-Z]+)(?: (.*?))?@@', lambda m: FILL[m.group(1)](m.group(2)), open(f).read()))
