"""Writes numbers.json: {"about", "by_hand": {key: {"value", "how"}}, "measured": {run: ...}}. by_hand comes from by_hand.py, measured from runs/*.json
(exp_inbox.py and exp_words_photos.py). Also writes figures.js (window.MLW_FIG: 300 messages of the inbox, eight photos and the measured curves, for drawings).
Deterministic: run it twice, get the same bytes."""
import json, os
import numpy as np
from by_hand import numbers
from inbox import CLUES, make_inbox
from photos import make_photos
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = ['table', 'splits', 'losses', 'small', 'deep', 'words', 'memory', 'topics', 'pairs', 'photos']


def clean(v):
    """Round only the last digits that differ between machines (12 significant), so the file is stable."""
    if isinstance(v, dict): return {str(k): clean(u) for k, u in v.items()}
    if isinstance(v, (list, tuple, np.ndarray)): return [clean(u) for u in v]
    if isinstance(v, (bool, np.bool_, str)) or v is None: return v
    v = 0.0 if abs(v) < 1e-12 else float(f'{float(v):.12g}'); return int(v) if v == int(v) and abs(v) < 1e9 else v


def dump(v, pad=0):
    """JSON with one key per line and arrays on one line."""
    if isinstance(v, dict) and set(v) - {'value', 'how', 'mean', 'sd', 'seeds', 'seeds won'}: return '{\n' + ',\n'.join(' ' * (pad + 1) + json.dumps(k) + ': ' + dump(u, pad + 1) for k, u in v.items()) + '\n' + ' ' * pad + '}'
    return json.dumps(v, ensure_ascii=False)


if __name__ == '__main__':
    N = {'about': "Canonical numbers of the ML fundamentals course's running world. Written by build_numbers.py; quote from here, three decimals in prose. by_hand is recomputed by a second route in check_world.py. In measured, mean and sd are over seeds; the lists follow the 'columns' beside them.",
         'by_hand': {k: {'value': clean(v), 'how': h} for k, (v, h) in numbers().items()}, 'measured': {r: clean(json.load(open(os.path.join(HERE, f'runs/{r}.json')))) for r in RUNS}}
    s = dump(N) + '\n'; json.loads(s); open(os.path.join(HERE, 'numbers.json'), 'w').write(s); print(len(N['by_hand']), 'by-hand keys,', len(s) // 1000, 'kB')
    b = make_inbox(seed=0); P, t = make_photos(8, seed=2, noise=.05); m = N['measured']
    fig = {'inbox': {'columns': CLUES + ['urgent', 'p'], 'rows': [[*clean(x), int(u), round(float(p), 3)] for x, u, p in zip(b['X'][:300], b['urgent'][:300], b['p'][:300])]}, 'photos': [{'torn': int(k), 'photo': np.round(p, 2).tolist()} for p, k in zip(P, t)],
           'tree_depth': m['splits']['tree_depth_400_messages'], 'learning_curve': m['splits']['learning_curve_loss'], 'boosting_rounds': m['splits']['boosting_rounds'], 'epochs': m['small']['300_messages_held_out_loss_by_epoch_nothing'], 'signal': m['deep']['signal_size_by_layer'], 'runs': m['deep']['six_broken_runs_and_more'], 'filters': m['photos']['learned_filters_seed_0']}
    s = '// written by build_numbers.py; do not edit\n(typeof window!=="undefined"?window:globalThis).MLW_FIG=' + json.dumps(clean(fig), separators=(',', ':')) + ';\n'; open(os.path.join(HERE, 'figures.js'), 'w').write(s); print('figures.js', len(s) // 1000, 'kB')
