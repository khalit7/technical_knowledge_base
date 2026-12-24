"""Writes ../parts/22_tda_data.js (window.TDA): the records that the figures of the Advanced tab draw.   python3 adv/build_adv.py
engine.json, autograd.json: the CPU, torch 2.16.0 on Linux (autograd_graph.py, autograd_lab.py here). engine_mps_2.14.1.json: Apple M1 Pro, torch 2.14.1, October 2026,
kept from the old page (section A3 of ../tensors_dispatcher_and_autograd/). sources.json: PyTorch's code at v2.16.0."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); J = lambda n: json.load(open(f'{H}/inputs/{n}.json')); eng, mps, E = J('engine'), J('engine_mps_2.14.1')['mps'], {}
assert eng['torch'].startswith('2.16.0') and J('autograd')['torch'].startswith('2.16.0')
for v in ['plain', 'checkpoint']:
    r = eng['cpu'][v]; E['cpu_' + v] = {'nodes': r['nodes'], 'order': r['order'], 'ops': r['backward_ops'], 'live': r['live_after_forward'], 'y': r['y_bytes'], 'sim': r['simulated_order_matches'], 'diff': r['max_grad_diff_vs_plain'], 'caller': r['engine_thread_is_caller']}
for v in ['plain', 'offload']:
    r = mps[v]; E['mps_' + v] = {'nodes': r['nodes'], 'order': r['order'], 'dev': r['mps_bytes_after_forward'], 'packed': r['n_packed'], 'packed_bytes': r['packed_bytes'], 'sim': r['simulated_order_matches'], 'diff': r['max_grad_diff_vs_plain'], 'caller': r['engine_thread_is_caller']}
E['mps_checkpoint_dev'] = mps['checkpoint']['mps_bytes_after_forward']; s = 'window.TDA=' + json.dumps({'eng': E, 'ag': J('autograd'), 'src': J('sources'), 'ten': {'versions': J('versions')}}, separators=(',', ':')) + ';\n'
assert '/home/' not in s; open(H + '/../parts/22_tda_data.js', 'w').write(s); print('22_tda_data.js', len(s))
