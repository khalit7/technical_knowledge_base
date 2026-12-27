"""Works out the by-hand facts and the real sizes a second way, and compares answers and counts with the kept runs. No card needed: python check_world.py (with ~/kb_data/cuda/env/bin/python, for the small GPT)."""
import glob, json, math, os, re, sys
import numpy as np
import by_hand as B
H = os.path.dirname(os.path.realpath(__file__)); F, S, bad, n = B.facts(), B.sizes(), [], 0; rd = lambda f: open(f'{H}/runs/{f}.txt').read()


def same(what, a, b, tol=0):
    global n; n += 1; ok = np.allclose(a, b, atol=tol, rtol=0) if tol else a == b
    if not ok: bad.append(what); print('BAD', what, a, '!=', b)


# ---- on paper, another way
q = F['launch over 10 numbers']; todo = list(range(10)); blocks = 0
while todo: todo = todo[4:]; blocks += 1
same('thread blocks', q['thread blocks'], blocks); same('idle', q['without work'], sum(i >= 10 for i in range(4 * blocks))); same('squares', q['squares'], (np.array(B.X) ** 2).tolist()); same('all twenty values of x and x * x differ', len(set(B.X + q['squares'])), 20)
g = np.arange(18).reshape(3, 6); w = F['launch over 3 rows and 6 columns']
for k, (r, c) in (('one cell', (1, 5)), ('another', (2, 3))):
    (br, bc), (tr, tc) = w[k]['thread block (row, column)'], w[k]['thread (row, column)']; same('place of ' + k, w[k]['place in memory'], int(g[br * 2 + tr, bc * 4 + tc])); same('cell of ' + k, [br * 2 + tr, bc * 4 + tc], [r, c])
same('2D idle', w['without work'], sum(r >= 3 or c >= 6 for r in range(4) for c in range(8)))
lane = np.array(B.X[:8]) > 0; grid = np.concatenate([np.tile(lane, (4, 1)), np.tile(~lane, (7, 1))]); same('warp, useful lane steps', F['a warp with two arms']['useful'], int(grid.sum())); same('warp, all', F['a warp with two arms']['lane steps'], grid.size)
total, reg = 0, {}                                              # the lost addition, played
for who, what in (s[0].split() for s in F['the lost addition']['steps']):
    if what == 'reads': reg[who] = total
    else: total = reg[who] + dict(zip('ABCD', B.LOSSES))[who]
same('lost addition', F['the lost addition']['wrong sum'], total); same('halving', F['sum by halving']['sum'], sum(B.EIGHT)); same('halving: all 15 numbers differ', len(set(sum(F['sum by halving']['rounds'], []))), 15)
a, b = np.array(B.A), np.array(B.B); m = F['matmul in tiles']; same('matmul', m['result (4 x 6)'], (a @ b).tolist())
seen = [(('A', r, k), ('B', k, c)) for r in range(4) for c in range(6) for k in range(7)]; same('plain loads', m['plain: numbers loaded'], 2 * len(seen)); same('tiled loads', m['tiled: numbers loaded'], len({(r // 2, c // 3, x) for (_, r, k), (_, _, c) in seen for x in ((('A', r, k)), ('B', k, c))}))
e = np.exp(F['softmax row']['scores']); same('softmax', F['softmax row']['shares'], (e / e.sum()), 6e-5); row = np.array(B.NORM, float); same('LayerNorm', F['LayerNorm row']['result'], (row - row.mean()) / row.std(), 6e-5)
def soft(z): z = np.exp(z - z.max()); return z / z.sum()
z = np.log(np.array(B.EXPS, float)); same('slope by moving each score a little', F['slope through softmax']['slope of each score'], [(soft(z + 1e-6 * d) - soft(z - 1e-6 * d)) @ B.SLOPE / 2e-6 for d in np.eye(4)], 1e-7)
E, V = np.concatenate(B.PIECES), np.concatenate(B.VALUES); same('online softmax', F['online softmax']['result'], float(E @ V / E.sum()), 1e-12)
u = np.frombuffer(bytes.fromhex(''.join(F['four bits']['bytes in hex'])), np.uint8); codes = np.stack([u & 15, u >> 4], 1).ravel().astype(int); same('codes out of the bytes', codes.tolist(), F['four bits']['codes']); same('4-bit result', F['four bits']['result'], float((codes - 8) @ np.array(B.VEC) * .1), 1e-9); same('no weight moves by more than half a step', bool(np.abs((codes - 8) * .1 - B.WEIGHTS).max() <= .05 + 1e-9), True)
busy_copy = busy_kernel = 0
for _ in range(3): busy_copy += 5; busy_kernel = max(busy_kernel, busy_copy) + 8
same('overlap', F['copy and calculate at once']['two streams'], busy_kernel); same('two cards', F['two cards']['sum'], (np.array(B.CARD0) + B.CARD1).tolist())

# ---- the real sizes, seen in the model itself
try:
    import torch; sys.path.insert(0, H + '/../../../topic_pytorch_ecosystem/src/model'); from model import GPTConfig, get_batch, make_model, n_params
    from torch.utils._python_dispatch import TorchDispatchMode
    class Look(TorchDispatchMode):
        def __init__(s): super().__init__(); s.mul = s.calls = 0; s.kinds = {}
        def __torch_dispatch__(s, f, t, args=(), kw=None):
            k = f.overloadpacket.__name__; s.kinds[k] = s.kinds.get(k, 0) + 1
            if k in ('mm', 'addmm', 'bmm', 'baddbmm'): x, y = [v for v in args if torch.is_tensor(v)][-2:]; s.mul += x.numel() * y.shape[-1]; s.calls += 1
            return f(*args, **(kw or {}))
    torch.set_num_threads(4); model = make_model(GPTConfig(attn='manual')); x, y = get_batch(model.cfg, 0)
    with Look() as look: _, loss = model(x, y)
    same('parameters', n_params(model), S['parameters']); same('multiplications forward', look.mul, S['multiplications forward']); same('matmuls forward, attention included', look.calls, S['matmuls forward without attention'] + 8); same('LayerNorms', look.kinds.get('native_layer_norm', 0), S['operations']['LayerNorm']['runs forward'])
    with Look() as back: loss.backward()
    same('multiplications in a training step', look.mul + back.mul, S['multiplications in a training step']); same('matmuls on the way back', back.calls, 2 * look.calls)
except ImportError: print('no torch here: the model was not looked at')

# ---- against the kept runs
runs = [os.path.basename(f)[:-4] for f in glob.glob(H + '/runs/*.txt')]
for r in runs:
    t = rd(r); same(f'{r}: no FAILED line, no home path', bool(re.search(r'FAILED|/home/|Traceback|used by somebody', t)), False)
    if r.startswith('s') and '.' not in r: same(f'{r}: ran to its end', 'exit code' in t, False)
t = rd('s02_bias'); same('who does what, noted by the threads', [int(v) for v in re.findall(r'^ +\d+ +\d+ +(\d+)', t, re.M)], list(range(12))); one = S["one window's scores"]
same('last piece', [int(v) for v in re.search(r'2752 numbers, (\d+) thread blocks of 256: (\d+) threads, untouched numbers (\d+)', t).groups()], [10, 2560, one['left out when rounded down']]); same('full', [int(v) for v in re.search(r'2752 numbers, (11) thread blocks of 256: (\d+) threads, untouched numbers (\d+)', t).groups()], [11, one['threads'], 0])
rows = re.findall(r'^((?:\(\d,\d\)\(\d,\d\) ){6})$', t, re.M); cell = re.findall(r'\((\d),(\d)\)\((\d),(\d)\)', rows[1])[5]; same('cell (1, 5)', [int(v) for v in cell], w['one cell']['thread block (row, column)'] + w['one cell']['thread (row, column)'])
same('loads: plain asks 16 times as often as tiles of 16', (lambda c: round(c[0] / c[1], 3))([int(v.replace(',', '')) for v in re.findall(r'op_global_ld\.sum inst ([\d,]+)', rd('s08_matmul.count'))][:2]), 16.0)
k = [float(v) for v in re.findall(r'op_ld\.ratio sector ([\d.]+)', rd('s07_rows_columns.count'))]; same('pieces per read: neighbours, a row apart', k[:2], [F['pieces of 32 bytes']['neighbours: pieces, bytes'][0], F['pieces of 32 bytes']['a row apart: pieces, bytes'][0]])
same('matmuls that a written token starts', int(re.search(r'Kernel2 (\d+)', rd('s22_gpt_graph'))[1]), S['matmuls forward without attention'])
for r in runs:                                                  # every answer is close to its reference
    if '.' in r: continue
    for name, d in re.findall(r'^answer \| (.*?) \| largest difference (\S+)', rd(r), re.M): same(f'{r}: {name}', float(d) < 2e-3, True)
N = json.load(open(H + '/numbers.json')); same('numbers.json is up to date', N['by_hand'], json.loads(json.dumps(F)))
print('OK' if not bad else 'BAD', f'{n} checks, {len(bad)} wrong'); sys.exit(bool(bad))
