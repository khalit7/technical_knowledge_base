"""Numbers and claims written in the text and in the figures of lesson 8, against l8.json, gpt_cpu.json and by hand. usage: python3 lesson8/check_numbers.py"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l8.json')); G = json.load(open(H + '/gpt_cpu.json')); S = D['share']; n = 0
raw = ''.join(open(f'{H}/../parts/20_read_{k}.html').read() for k in 'abc')
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', open(H + '/../../index.html').read().split('id="t-read"')[1].split('id="t-adv"')[0]))); sq = page.replace(' ', '')
def ok(cond, what):
    global n; n += 1; assert cond, what
def says(*parts):
    for p in parts: ok(p.replace(' ', '') in sq, 'not on the page: ' + p)
V = [10, 20, 30, 40, 50, 60]; pos = lambda sh, st, o: [o + i * st[0] + (j * st[1] if len(sh) > 1 else 0) for i in range(sh[0]) for j in range(sh[1] if len(sh) > 1 else 1)]; steps = lambda p: [b - a for a, b in zip(p, p[1:])]
# storage and strides
P = {k: v['out'] for k, v in D['programs'].items()}
ok(P['storage'] == '24\n[0, 0, 32, 65, 0, 0, 160, 65]' and P['strides'] == '(3, 1)\n(12, 3, 1)', 'storage'); ok(1 * 3 + 2 * 1 == 5 and 1 * 12 + 2 * 3 + 0 == 18 and 64 * 43 == 2752, 'by hand'); ok(D['strides']['(8, 64, 43)'] == [2752, 43, 1] and D['numpy strides'] == [12, 4], 'strides')
# views: the figure's data against PyTorch's
fig = open(H + '/../parts/51_js_sv_figs.js').read(); VW = re.search(r'VW=\[(.*?)\];', fig, re.S).group(1)
for name, e in [('grid.t()', 'grid.t()'), ('grid[1]', 'grid[1]'), ('grid[:, 1]', 'grid[:, 1]'), ('grid[:, 1:]', 'grid[:, 1:]')]:
    m = re.search(r"\['" + re.escape(name) + r"',(\[\[.*?\]\]),'(\(.*?\))','(\(.*?\))',(\d),(\[.*?\])\]", VW); s = S[e]; t = lambda x: list(eval(x))
    ok(t(m[2]) == s['shape'] and t(m[3]) == s['stride'] and int(m[4]) == s['offset'] and json.loads(m[5]) == s['places'] == pos(s['shape'], s['stride'], s['offset']) and sum(json.loads(m[1]), []) == [V[p] for p in s['places']], name)
ok(S['grid[:, ::2]']['stride'] == [3, 2] and S['grid[:, ::2]']['offset'] == 0, 'every second')
ok(P['puzzle'] == 'tensor(-1.)\nTrue\ntorch.Size([1000000])', 'puzzle'); says('tensor(-1.)', 'torch.Size([1000000])')
# the table of who shares
for e in ['grid[1]', 'grid[:, 1]', 'grid[:, 1:]', 'grid[:, ::2]', 'grid.t()', 'grid.transpose(0, 1)', 'grid.permute(1, 0)', 'grid.unsqueeze(0)', 'grid.squeeze()', 'grid.view(6)', 'grid.expand(4, 2, 3)', 'grid.reshape(6)', 'grid.flatten()', 'grid.contiguous()', 'grid.to("cpu")', 'grid.t().view(3, 1, 2)', 'grid[:, 0].view(2, 1)']: ok(S[e]['shares'], e)
for e in ['grid[[0, 1]]', 'grid[grid > 0]', 'grid + 0', 'grid.clone()', 'grid.t().reshape(6)', 'grid.t().flatten()', 'grid.t().contiguous()', 'grid.to(torch.float64)', 'grid.repeat(1, 1)']: ok(not S[e]['shares'], e)
ok(S['grid.contiguous()']['itself'] and S['grid[1]']['contiguous'] and S['grid[1]']['offset'] == 3 and not S['grid[:, 0].view(2, 1)']['contiguous'], 'contiguous'); ok(S['grid.t().view(3, 1, 2)']['stride'] == [1, 6, 3], 'view 3 1 2'); says('(1, 6, 3)')
C = D['change']; ok([C[k] for k in C] == [True, True, False, False, True, True, False, True, False], C); ok(P['same'] == 'True\nFalse\nTrue', 'same')
# expand
ok(P['expand'].endswith('(1, 0)\n6 elements, 8 bytes') and D['broadcast_tensors'][1] == [1, 0] and D['broadcast shares'] and D['one row stretched'] == [1000000, 4000], 'expand')
W = D['wide']; ok(W['wide += 1'] == 'error' and W['wide[0, 0] = 7'] == {'wide': [[7.] * 3, [200.] * 3], 'col': [[7.], [200.]]} and W['wide = wide.clone(); wide += 1'] == {'wide': [[101.] * 3, [201.] * 3], 'col': [[100.], [200.]]}, 'wide')
ok(D['repeat'] == [True, 24] and D['function changes its input'] and D['guess, truth'] == [[0, 1], [1, 0]] and P['view'].endswith('\n0 4'), 'repeat, function, guess, address')
# contiguous
for e, st in [('grid.t()', [3, -2, 3, -2, 3]), ('grid[:, 1:]', [1, 2, 1])]: ok(steps(S[e]['places']) == st, e)
says('0, 3, 1, 4, 2, 5', '+3, −2, +3, −2, +3', '+1, +2, +1'); ok(len({D['eval'][e]['error'] for e in ['grid.t().view(6)', 'grid[:, 1:].view(4)', 'y[:, 1:].view(-1)', 'grid.t().view(2, 3)']} | {D['programs']['puzzle']['error']}) == 1, 'one message')
ok(D['copy'] == {'grid.t().reshape(6)': 24, 'a.t().reshape(1_000_000)': 4000000}, 'copy'); T = [V[p] for p in S['grid.t()']['places']]; ok([T[:3], T[3:]] == [[10, 40, 20], [50, 30, 60]], 'mixed'); says('[[10, 40, 20], [50, 30, 60]]')
# cache lines, files, memory kept
L = D['lines']; ok(L['line size of this computer'] == 64 and L['a[0]'] == 63 and L['a[:, 0]'] == L['a.t()[0]'] == 1000 and 4000 / 64 == 62.5 and round(1000 / 63) == 16 and L['(a.t() + 1).stride()'] == [1, 1000], 'lines')
ok(P['keep'] == '4000 4000000\n4001577\n5545' and D['saved']['a[0] and a[1]'] < 4002000 and D['loaded']['share'], 'files'); ok(D['kept'] == {'views': 88064000, 'clones': 172000} and 8 * 64 * 43 * 4 == 88064 and 43 * 4 == 172, 'kept'); says('4,001,577', '5,545', '88,064', '172,000')
c = G['by name']; ok(G['calls'] - c['aten.detach.default'] == 137 and sum(c[f'aten.{k}'] for k in ['view.default', 't.default', 'transpose.int', 'split.Tensor']) == 72, 'gpt'); says('137 calls', '72 of the 137')
K = json.load(open(H + '/gpt_kept.json'))['bytes per batch']; ok([K[k + ' | no backward'] for k in ['scores[0, 0]', '.clone()', '.detach()', '.detach().clone()']] == [34765312, 34677420, 88064, 172] and K['scores[0, 0] | after backward'] == 88064 and K['.clone() | after backward'] == 172, 'kept by the record'); says('34,765,312', '34,677,420', '34.8 GB'); ok(round(sum(G['bytes if copied'][f'aten.{k}'] for k in ['view.default', 't.default', 'transpose.int', 'split.Tensor']) / 1e6) == 51 and G['calls with autocast'] == 185, '51 MB')
Q = D['more']; ok(Q.pop('clones') == {'grid.t()': [[1, 3], False], 'grid[:, 1:]': [[2, 1], True], 'grid[:, 0]': [[1], True]} and Q.pop('grid[0:2] shares, grid[[0, 1]] shares') == [True, False] and Q.pop('same numbers'), 'clones'); ok(Q == {'turned.view(3, 1, 2)': [1, 6, 3], 'turned.clone().stride()': [1, 3], 'cut': [12, 1, 6, 3], 'channels_last': [60, 1, 15, 3], 'cl.view(2, 3, 20)': [60, 1, 3]} and P['joins'] == '(1, 3)\n(2, 1)\n(2, 1)' and P['permute'] == '(12, 3, 1)\n(12, 1, 3)\n(12, 1, 3)\n(24, 12, 3, 1)', 'joins')
w = D['wide calls']; ok([w[k][1] for k in ['wide += 1', 'wide[0, 0] = 7', 'wide[0] = 7']] == ['unsupported operation', 'no error', 'no error'] and w['wide[0, 0] = 7'][0][-1] == ['aten.fill_.Scalar', []], 'wide calls'); ok(D['from_numpy'] == {'same address': False, 'p[1]': -1.0} and 'Autograd' not in D['inference keys'], 'from_numpy')
ok([w[k][1] for k in ['wide[0, 0] += 1', 'wide[0] += 1', 'wide[0] = torch.tensor(7.)']] == ['no error'] + ['unsupported operation'] * 2, 'wide, more')
ok(34677248 + 88064 == 34765312 and 34677248 + 172 == 34677420 and round(K['loss | no backward'] / 1e5) == 348 and K['loss.item() | no backward'] == 0, 'parts'); M = json.load(open(H + '/gpt_kept.json'))['malloc per batch, after backward']; ok(88000 < M['.clone()'] < 93000 and M['.detach().clone()'] < 1000, 'emptied record'); says('34,677,248')
lab = json.load(open(H + '/lab.json')); ok(sum(len(v) for v in lab.values()) == 156, 'lab'); says('156 cases')
ok(D['torch'].startswith('2.16.0'), 'version'); print(n, 'checks, all right')
