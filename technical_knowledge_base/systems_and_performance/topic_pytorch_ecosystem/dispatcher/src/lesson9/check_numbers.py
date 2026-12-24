"""Numbers and claims written in the text and in the figures of lesson 9, against l9.json, gpu_add.txt and by hand. usage: python3 lesson9/check_numbers.py"""
import html, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l9.json')); P = D['programs']; n = 0
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', open(H + '/../../index.html').read().split('id="t-read"')[1].split('id="t-adv"')[0]))); sq = page.replace(' ', ''); fig = open(H + '/../parts/51_js_dp_figs.js').read()
def ok(cond, what):
    global n; n += 1; assert cond, what
def says(*parts):
    for p in parts: ok(p.replace(' ', '') in sq, 'not on the page: ' + p)
ok(D['torch'].startswith('2.16.0'), 'version')
# the puzzle and the cure
L = P['puzzle'].split('\n'); ok(L[0] == P['cure'].split('\n')[0] == P['cure'].split('\n')[1] == 'tensor([0.0900, 0.6652, 0.2447])', 'shares'); [says(x) for x in L[:2]]; ok(L[2].startswith("NotImplementedError: Could not run 'aten::_softmax' with arguments from the 'SparseCPU' backend. This"), 'sparse')
# kernels
K = P['kernels'].split('\n'); names = K[1].split(', '); ok(K[0] == '19' == str(len(names)) and {'CPU', 'CUDA', 'SparseCPU', 'Meta', 'Autograd[alias]'} <= set(names) and sum('[alias]' in x for x in names) == 2, 'kernels'); says('Nineteen')
# keys
k = [re.search(r'\((.*)\)', x)[1].split(', ') for x in P['keys'].split('\n')]; ok(k[0] == k[1] == k[2] == ['CPU', 'ADInplaceOrView', 'AutogradCPU', 'AutocastCPU'] and k[3] == ['SparseCPU'] + k[0][1:] and k[4] == ['CPU', 'AutocastCPU'], 'keys')
ok(D['dense + sparse']['keys'].index('SparseCPU') > D['dense + sparse']['keys'].index('(CPU') and D['dense + sparse']['value'] == [1, 4], 'dense + sparse')
# the table by hand
S = D['slots']; ok(all((S[o][c] != 'empty') == ((o, c) != ('_softmax', 'SparseCPU')) for o in ['add.Tensor', 'relu', '_softmax'] for c in S[o]), 'table'); ok(P['table'].count('True') == 11 and P['table'].count('False') == 1 and re.search(r'_softmax\s+SparseCPU\s+False', P['table']), 'table program')
T = D['dtypes']; ok(len(T) == 15 and sum(v[0] for v in T.values()) == 12 and [t for t in T if T[t][1]] == ['float16', 'bfloat16', 'float32', 'float64'], 'dtypes'); says('float32, int64 and ten others of the fifteen types')
# the stops
A = P['add'].split('\n'); ok(A == ['tensor([11., 22.])', 'tensor([11., 22.], grad_fn=<AddBackward0>)', 'tensor([11., 22.])'], 'add'); R = P['route'].split('\n'); ok(R[:4] == ['_ops::add_Tensor::call', 'VariableType::add_Tensor', '_ops::add_Tensor::redispatch', 'wrapper_CPU_add_Tensor'] and all(x.endswith('True') for x in R[4:]) and [x.split(':  ' if i else ': ',1)[1].strip() for i, x in enumerate(P['inside'].split('\n'))] == [str([R[0], R[3]])] * 2 and 'AutogradCPU' in D['outside tensor, inside the mode'], 'route'); ok('fallthrough' in D['passed over'], 'passed')
G = open(H + '/gpu_add.txt').read(); ok('AutogradCUDA' in G and 'wrapper_CUDA_add_Tensor' in G and 'Expected all tensors to be on the same device, but found at least two devices, cuda:0 and cpu!' in G, 'card'); says('Expected all tensors to be on the same device, but found at least two devices, cuda:0 and cpu!', 'wrapper_CUDA_add_Tensor')
# pieces
Q = P['pieces'].split('\n'); ok([re.sub(r'aten\.|\.default', '', x).split(None, 1)[1] for x in Q[:4]] == ['_softmax', 't, addmm', '_log_softmax, nll_loss_forward', 'relu'] and Q[4] == 'AddmmBackward0', 'pieces'); ok(all(S[o]['CPU'] == 'math kernel' for o in ['softmax.int', 'linear', 'cross_entropy_loss']) and S['t']['CPU'] == 'default backend kernel' and S['softmax.int']['SparseCPU'] == 'math kernel' and S['add.Tensor']['AutogradCPU'] == 'autograd kernel', 'stand-ins')
# all slots
Z = D['slot kinds']; order = ['kernel', 'default backend kernel', 'math kernel', 'empty']
for key in ['CPU', 'CUDA', 'SparseCPU']:
    v = [Z[key][o] for o in order]; ok(sum(v) == 3129, key); says(' '.join([key] + [f'{x:,}' for x in v])); ok(f"['{key}',{json.dumps(v, separators=(',', ':'))}]" in fig, 'figure ' + key)
ok(1168 / 3129 > 1 / 3 and round(3129 / 190) == 16 and P['ask'].split('\n') == ['aten::softmax.int SparseCPU True', 'aten::_softmax SparseCPU False'], 'shares of empty slots'); ok(1e6 * 1e6 * 4 == 4e12, '4 TB')
# the two errors
u, v = [x.strip().split('\n') for x in P['two'].split('\n\n')]; u = [x.strip() for x in u]; v = [x.strip() for x in v if x.strip()]; ok(len(v) == 5 and u[:5] == v and v[1] == 'wrapper_CompositeImplicitAutograd_int_softmax' and u[5:] == ['wrapper_CPU__softmax', 'softmax_lastdim_kernel_impl'], 'two')
# the small GPT
g = D['gpt']; f = {re.sub(r'aten\.|\..*$', '', a.replace('aten.', '')): b for a, b in g['forward']['by name'].items()}; ok(P['gpt'].startswith('142 forward, 295 backward') and g['forward']['calls'] == 142 == sum(f.values()) and g['backward']['calls'] == 295, 'counts')
V = ['view', 't', '_unsafe_view', 'transpose', 'split', 'detach']; ok([f[x] for x in V] == [35, 17, 17, 16, 4, 5] and 35 + 17 + 17 + 16 + 4 == 89 and 89 - 17 == 72, '89')
Y = {k.split('.')[1]: v for k, v in g['same storage'].items()}; ok({k for k, v in Y.items() if v[0]} == set(V) and all(Y[k][0] == Y[k][1] for k in V), Y)
ok([f[x] for x in ['addmm', 'add', 'native_layer_norm', '_scaled_dot_product_flash_attention_for_cpu', 'gelu', 'mm', '_log_softmax', 'nll_loss_forward']] == [16, 9, 9, 4, 4, 1, 1, 1] and [f[x] for x in ['embedding', 'arange']] == [2, 1] and 89 + 45 + 3 == 137, 'bars')
for a, b in [('view', 35), ('t', 17), ('_unsafe_view', 17), ('transpose', 16), ('split', 4), ('addmm', 16), ('add', 9), ('layer norm', 9), ('attention', 4), ('gelu', 4), ('mm', 1), ('_log_softmax', 1), ('nll_loss', 1), ('embedding', 2), ('arange', 1)]: ok(f"['{a}',{b}]" in fig, 'bar ' + a)
ok(D['note'] == [['None'], 'AddBackward0'], 'note'); ok([round(x, 4) for x in D['sparse softmax']] == [.7311, .2689], 'sparse softmax'); says('0.7311 and 0.2689')
for a, b in D['old names'].items(): says(f"{b.replace('Tensor', '')} for {a}")
ok(g['linear layers'] == 17 and g['with bias'] == 16 and g['backward']['by name']['aten.mm.default'] == 34 and g['no_grad']['calls'] == 137 and g['inference_mode']['calls'] == 85 and {'aten.linear.default', 'aten.layer_norm.default', 'aten.cross_entropy_loss.default'} <= set(g['inference_mode']['by name']), 'layers'); ok([x.split('.')[1] for x in D['linear, three dimensions'][-4:]] == ['view', 't', 'addmm', '_unsafe_view'], 'linear')
ok([x.split()[-1] for x in P['types_seen'].split('\n')] == ['torch.float32', 'torch.float32', 'torch.float64', 'torch.float64'] and 'mul' in P['types_seen'].split('\n')[2], 'types')
# round 1: what watching adds, what it leaves out, and the way back
q = D['profiler']; ok(q['detach forward'] == 0 and q['detach backward'] == 52 == q['parameters'] and q['detach, second backward'] == 0 and q['add_, second minus first'] == 52 and q['forward, all aten events'] == 473 and 142 - 5 == 137 and 295 - 57 + 52 == 290, 'profiler'); says('142 − 5 = 137 calls forward', '295 − 5 = 290 on the way back', '89 of 137', '473 calls'); ok("'detach'" not in fig, 'bar detach')
bk = {k.split('.')[1]: v for k, v in g['backward']['by name'].items()}; ok([bk[x] for x in ['view', 't', 'detach', 'mm', 'sum', 'transpose', 'add', 'cat']] == [68, 68, 57, 34, 17, 16, 9, 4] and 68 + 68 + 16 + 52 == 204, 'way back')
B = D['way back shapes']; ok(sum(k == 'sum' and a[0][0] == 512 and r[0] == 1 for k, a, r in B) == 16 and ['sum', [[8, 64, 256]], [1, 64, 256]] in B and sum(k == 'add' and r == [8, 64, 256] for k, a, r in B) == 8 and ['add', [[43, 256]], [43, 256]] in B and sum(k == 'cat' and len(a) == 3 for k, a, r in B) == 4, 'shapes of the way back')
ok(not any('softmax.' in k and 'log' not in k for k in g['forward']['by name']), 'no softmax in the GPT')
w = D['softmax']; ok(w['mode'][0] == 'aten._softmax.default' and w['mode, inference_mode'] == ['aten.softmax.int'] and w['note'] == 'SoftmaxBackward0' and w['x + 1'] == ['aten.add.Tensor'] and 'fallthrough' in w['passed'] and S['softmax.int']['AutogradCPU'] == 'math kernel' == S['softmax.int']['CPU'] and S['_softmax']['AutogradCPU'] == 'autograd kernel' == S['t']['AutogradCPU'], 'the walk of softmax')
ok(S['cudnn_convolution']['CPU'] == 'empty' and S['cudnn_convolution']['CUDA'] == 'kernel' and len(D['743 minus 740']) == 3 and 'aten::silu_backward' in D['743 minus 740'], 'empty CPU slot')
ok("is only available for these backends: [CPU, CUDA, HIP, MPS, IPU, XPU, " in D['errors']['softmax sparse'] and ', AutogradCPU, ' in D['errors']['softmax sparse'] and ', AutocastCPU, ' in D['errors']['softmax sparse'], 'list'); ok(set(D['ShowTypes on the GPT']['types']) == {'torch.float32', 'torch.int64'}, 'ShowTypes')
X = open(H + '/gpu_mix.txt').read().split('\n'); ok(X[0].startswith('tensor([2., 3.]') and X[1].startswith('RuntimeError Expected all tensors'), 'no dimensions'); ok(D['ADInplaceOrView'] == {'out': 864, 'in place': 203, 'view': 42} and 864 + 203 + 42 == 1109 and D['own operator'] == {'python': {'grad': [3, 3, 3], 'warned': True}, 'numpy': {'grad': None, 'warned': True}} and D['autocast casts, two forwards in one block'] == [43, 10] and D['casts of parameters, others'] == [[33, 10], [0, 10]] and D['autocast casts, a new block each'] == [43, 43], 'Advanced')
o = D['order of keys']; ok(o['Dense'] < o['Sparse'] < o['Python'] < o['ADInplaceOrView'] < o['AutogradFunctionality'] < o['AutocastCPU'], 'order'); a = D['while the mode runs: autograd asleep, modes on']; ok([x[0] for x in a] == ['aten._softmax.default', 'aten.embedding.default'] and all(x[1:] == [True, 0] for x in a) and D['while the mode is on: modes on, key on the list'] == [1, True] and D['switched on again inside'] > 5 and D['autograd asleep outside a mode'] is False, 'rule')
ok(D['embedding, profiler'] == ['aten::embedding', 'aten::index_select'] and D['two modes'] == [['aten.relu.default']] * 2 and D['sin_'] == {'mode': ['aten.clone.default', 'aten.sin_.default'], 'slopes right': True} and D['inference_mode, other thread and this one'] == [False, True], 'inner calls, two modes, sin_, threads')
ok('aten::as_strided' in D['errors']['split sparse'] and S['split.Tensor']['SparseCPU'] == 'default backend kernel' == D['slot of t, sparse'] and S['scaled_dot_product_attention']['CPU'] == 'math kernel' and D['sin of whole numbers'] == 'torch.float32', 'filled is no promise')
b4 = D['before each detach']; ok(len(b4) == 5 and sum('attention' in x for x in b4) == 4 and sum('_log_softmax' in x for x in b4) == 1, b4); ok(4 * (3 + 1) + 2 == 18 == 35 - 17 and 4 * 4 + 1 == 17, 'views'); print(n, 'checks, all right')
