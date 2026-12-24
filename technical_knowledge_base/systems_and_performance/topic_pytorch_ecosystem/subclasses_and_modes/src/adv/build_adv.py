"""Recorded runs of the Advanced tab: inputs/*.json to ../parts/22_sm_data.js (window.EXT). Run: python3 -B adv/build_adv.py (plain Python).
subclasses.json and real_subclasses.json: subclasses.py and real_subclasses.py run on torch 2.16.0; quotes.json: source text with its version;
timing_2.14.1.json: old times of an Apple M1 Pro, kept from the page Extending PyTorch."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); J = lambda n: json.load(open(f'{H}/inputs/{n}.json'))
tidy = lambda s, n: None if s is None else (lambda t: t[:n] + ('...' if len(t) > n else ''))(re.sub(r'\s+', ' ', s).strip())
sub, real = J('subclasses'), J('real_subclasses'); X = {'levels': {}, 'param_detach_error': tidy(sub['parameter_detach_error'], 400), 'sub_ref_loss': sub['ref_loss']}
for k, v in sub['levels'].items():
    X['levels'][k] = {'ev': [[e['level'][0], e['phase'][0], e['op'], e['sub']] for e in v['events']], 'ns': v['n_setup'], 'nf': v['n_forward'], 'nb': v['n_backward'], 'n': v['n_events'], 'loss': v['loss'], 'loss_type': v['loss_type'], 'grad_type': v['grad_type'], 'hist': v['ops_hist']}
X['int8'] = sub['int8']; X['real'] = []
for r in real['real']:
    d = {k: r.get(k) for k in ('label', 'class', 'inner', 'inner_bytes', 'keyset', 'mixed_error', 'mm_on_cpu', 'error')}
    if r.get('aten_calls'): d['aten_calls'] = [c.replace('aten.', '').replace('.default', '') for c in r['aten_calls'] if 'randn' not in c]
    X['real'].append(d)
X['modes'] = real['modes']; X['timing'] = J('timing_2.14.1'); X['quotes'] = J('quotes')
open(f'{H}/../parts/22_sm_data.js', 'w').write('// Recorded runs of the Advanced tab (written by adv/build_adv.py from adv/inputs/*.json; do not edit)\nwindow.EXT=' + json.dumps(X, separators=(',', ':'), ensure_ascii=True).replace('</', '<\\/') + ';\n')
