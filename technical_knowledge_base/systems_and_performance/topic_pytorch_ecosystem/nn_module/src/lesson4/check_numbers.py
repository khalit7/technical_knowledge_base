"""Numbers and claims written in the text and in the figures of lesson 4, against l4.json, the world's f03, and by hand. usage: python -B lesson4/check_numbers.py"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l4.json')); P = D['programs']; n = 0
raw = open(H + '/../../index.html').read()
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', raw, flags=re.S)))); sq = page.replace(' ', '')
def ok(cond, what):
    global n; n += 1; assert cond, what
def says(*parts):
    for p in parts: ok(p.replace(' ', '') in sq, 'not on the page: ' + p)
L, M = D['puzzle']['list'], D['puzzle']['ModuleList']; f4 = lambda v: f'{v:.4f}'
# counts by hand
emb, lin, out = 43 * 32, 32 * 32 + 32, 32 * 43 + 43
ok((emb, lin, out) == (1376, 1056, 1419) and emb + 2 * lin + out == 4907 == L['all'] == M['all'] == M['seen'] and L['seen'] == emb + out == 2795 and L['not one bit changed'] == 2 * lin == 2112 and M['not one bit changed'] == 0, 'counts')
ok(L['unchanged'] == ['layers.0.weight', 'layers.0.bias', 'layers.1.weight', 'layers.1.bias'], 'which'); says('43 × 32 = 1,376', '32 × 32 + 32 = 1,056', '32 × 43 + 43 = 1,419', 'That makes 2,795', '1,376 + 2,112 + 1,419 = 4,907')
# the runs, equal to the world's
last = lambda r: r['out'].split()[-1]
ok(last(L) == '2.3205' and last(M) == '2.0995' and D['f03'][0].endswith('2.3205') and D['f03'][1].endswith('2.0995'), 'f03'); ok(L['out'].split('\n')[1].endswith('3.8307') and M['out'].split('\n')[1].endswith('3.8307'), 'step 0'); says('from 3.83 to 2.32', 'reaches 2.10', '3.8307')
a, b = sorted(r[1] for r in D['seeds']), sorted(r[2] for r in D['seeds']); ok(len(a) == 5, 'five'); says(f'between {a[0]} and {a[-1]}', f'between {b[0]} and {b[-1]}')
ok(D['largest slope of layer 0 in the first step'] == .0169 and round(L['largest slope left in .grad']['layers.0.weight'], 1) == 10.0 and L['largest slope left in .grad']['out.weight'] is None, 'slopes'); says('0.0169 after one step and 10.0 after 300')
ok(D['late'] == {'model': 4907 + lin, 'optimiser': 4907}, 'late'); says('5,963'); ok([k for k, v in D['one update'].items() if not v] == L['unchanged'], 'one update')
# section 1
for k, row in (('a_list', ('1.6839', '1.1621', '1.0488')), ('a_list, second forgotten', ('1.6839', '1.5673', '1.4767'))): ok([l.split()[-1] for l in P[k]['out'].split('\n')] == list(row), k); says(' '.join(row))
ok(D['forgotten table unchanged'], 'second'); ok(D['gpt']['parameters'] == 52 and 52 * 2 == 104, '52'); ok(P['module']['out'].split() == ['step', '0', 'loss', '1.3002', 'step', '1', 'loss', '0.8886'], 'module')
# Linear by hand, the square trap, the start
W, bias, h = [[1, 0, 2], [1, -1, 1]], [10, 20], [1, 2, 3]; r = [sum(x * w for x, w in zip(h, row)) + c for row, c in zip(W, bias)]; ok(r == [17, 22] and P['linear']['out'].startswith('tensor([17., 22.]'), 'linear')
s = D['square']; ok(s['with .T'] and s['without'] > 1 and 'cannot be multiplied' in s['not square']['error'], 'square'); ok(abs(32 ** -.5 - .18) < .004, 'range')
# buffers
ok(D['look']['one column'] == [2, 4, 3, 5] and D['look']['parameters'] == ['table.weight'] and D['look']['state_dict'] == ['back', 'table.weight'] and D['look']['register_buffer the same'] and D['look']['persistent=False'] == {'state_dict': ['table.weight'], 'moved': 'torch.float64'}, 'buffer'); ok('error' not in P['look, buffer'] and 'error' in P['look'], 'look')
# to
t = D['to']; ok(t['returns the module itself'] and t['the same Parameter object'] and not t['tensor.to is the tensor'] and t['a bool buffer after .to(float64)'] == 'torch.bool', 'to')
# dropout
ok(D['F.dropout after eval()'][0] == 484 and D['dropout in a list after eval()'], 'dropout'); says('484 of 1,000'); ok(P['four']['out'].split('\n') == ['train             False True', 'train and no_grad False False', 'eval              True True', 'eval and no_grad  True False'] or [l.split()[-2:] for l in P['four']['out'].split('\n')[1:]] == [['False', 'True'], ['False', 'False'], ['True', 'True'], ['True', 'False']], 'four')
# loading
q = D['reload']; ok(all(v['said'] == '<All keys matched successfully>' for v in q.values()) and q['ModuleList']['trained'] == q['ModuleList']['loaded into a new model'], 'reload'); says(f"3 {f4(q['list']['trained'])} {f4(q['list']['loaded into a new model'])}", f"7 {f4(q['ModuleList']['trained'])} {f4(q['ModuleList']['loaded into a new model'])}")
v = D['load']['strict=False']; ok(v['right'] == 2.144, 'right'); says(f"{f4(v['loss'])} instead of {f4(v['right'])}"); ok('size mismatch' in P['load, other width']['error'] and 'matched' in P['load, repaired']['out'], 'load'); ok(D['snapshot'] == {'state_dict follows the model': True, 'deepcopy does not': True, 'requires_grad': False}, 'snapshot')
# tied
t = D['tied']; ok(t['numbers'] == [4907, 4907 - emb] and t['largest difference from the sum'] == 0, 'tied'); w = [f4(x).replace('-', '−') for x in t['its slopes']]; says(*w); ok(abs(round(t['its slopes'][0], 4) + round(t['its slopes'][1], 4) - round(t['its slopes'][2], 4)) < 1e-9, 'sum')
# Advanced
g = D['gpt']; ok((g['state_dict'], g['numbers'], g['numbers in state_dict'], g['bytes'], g['bytes of the entries'], g['file']) == (53, 3186944, 3197952, 12747776, 12791808, 12761515) and g['numbers in state_dict'] - g['numbers'] == 43 * 256 == 11008, 'gpt'); says('3,186,944', '3,197,952', '12,747,776', '12,791,808', '12.76 MB', '11,008'); ok(round(g['file'] / 1e6, 2) == round(g['file, another name'] / 1e6, 2) == 12.76, 'file')
ok(g['one storage after torch.load'] and 'share memory' in g['save'] and g['save_model']['entries'] == 52 and g['save_model']['left out'] == ['tok.weight'] and g['load_model'] == {'tied': True, 'equal': True} and g['two values'] == 2 and g['meta tied'] and not g['tied after to_empty'] and not g['tied after assign=True'] and g['tied after deepcopy'] and g['tied after to'] and g['safetensors'] == '0.8.0', 'tied gpt')
says(*[f4(x) for x in g['hooks']]); ok(not g['hook runs with .forward()'] and D['order'][0] == 'own' and D['bias=False'] == {'names': ['weight'], 'noted': {'weight': True, 'bias': False}}, 'inside')
ok(g['torch.export parameters'] == 53, 'export')
# review round 1
R = D['round 1']; ok(R['one step, list, equal'] and not R['one step, ModuleList, equal'] and not D['forgotten table has requires_grad'], 'look what moves')
o = R['optimiser made before .to']; ok(o['same objects'] and o['moves'] and o['losses'][1] < o['losses'][0] and not R['to meta, same objects'], 'optimiser and .to'); o = R['after a step, then .to']; ok(o['memory'] == 'torch.float32' and o['weight'] == 'torch.float64' and 'error' in o['next step'] and len(o['remembers']) == 2, 'memory')
ok(R['list, layers moved by hand']['unchanged'] and R['buffers after .to(float64)'] == ['torch.int64', 'torch.float64'] and R['plain tensor under a Buffer name'], 'moves'); ok('Linear' in R['print'] and '(p)' not in R['print'] and '(b)' not in R['print'], 'print')
ok(R['a step in eval() moves'] and R['dropout 0.2 keeps as'] == [0.0, 1.25] and R["Linear's old table is gone"] and R['assign=True from a loaded file'] == {'tied': False, 'same numbers': True, 'parameters': 53}, 'rest')
says(json.load(open(H + '/gpu.json'))['list net on a card']['error'].split(': ', 1)[1])
# review round 2
R = D['round 2']; r = [[sum(x * w for x, w in zip(v, row)) + c for row, c in zip(W, bias)] for v in ([1, 2, 3], [0, 1, 1])]; ok(r == [[17, 22], [12, 20]] and '[12., 20.]' in P['linear']['out'], 'rows'); ok(R['shapes'] == [[512], [512, 32], [512, 32], [512, 32], [512, 43]], 'shapes')
o = R['other optimisers, a step, .to(float64), a step']; ok(all(o[k]['error'] is None and o[k]['memory'] == ['torch.float32'] for k in ('SGD, momentum', 'RMSprop', 'Adagrad')) and o['AdamW']['error'], 'other optimisers')
ok(R['tied after .to(torch.float64)'] and not R['tied after .to(meta)'] and R['two in a row are one'] and R['score of 7 by row 7'], 'round 2')
# figures and Try it
fig = open(H + '/../parts/51_js_mo_figs.js').read(); ok(all(x in fig for x in ("['table',1376],['layer 0',1056],['layer 1',1056],['out',1419]", 'WT=[[1,0,2],[1,-1,1]],bi=[10,20],o=[17,22],m=[7,2]', "'2.3834','3.1389'", "'2.1440','2.1440'", *w)), 'figures')
ok(json.loads(re.search(r'const LAB=(\{.*?\});\n', raw).group(1)) == D['lab'], 'lab')
ok(D['torch'] == '2.16.0+cu132', 'version'); print(n, 'checks, all right')
