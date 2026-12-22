"""Writes numbers.json (every canonical number, by key, each with how it was obtained), grown_fig.js (small data for figures)
and runs/held_out_by_story.json, from by_hand.py and the trained models. Deterministic: run it twice, get the same bytes.

numbers.json: {"by_hand": {key: {"value", "how"}}, "grown": {key: {"value", "how"}}, "about": ...}"""
import json, os
os.environ.setdefault('OMP_NUM_THREADS', '8')
import numpy as np
import prepare
from by_hand import numbers
from model import embed, forward, softmax, log_softmax, relu
HERE, DATA = prepare.HERE, prepare.DATA
SEEDS = range(5)
load_model = lambda n: {k: v.astype(np.float64) for k, v in np.load(os.path.join(DATA, f'ckpt/{n}.npz')).items()}


def clean(v):
    """Round only the last digits that differ between machines (12 significant), so the file is stable."""
    if isinstance(v, dict): return {k: clean(u) for k, u in v.items()}
    if isinstance(v, (list, tuple, np.ndarray)): return [clean(u) for u in v]
    if isinstance(v, (bool, np.bool_, str)) or v is None: return v
    if isinstance(v, (int, np.integer)): return int(v)
    v = 0.0 if abs(v) < 1e-14 else float(f'{float(v):.12g}')
    return int(v) if v == int(v) and abs(v) < 1e9 else v


def grown():
    N = {}
    put = lambda k, v, how: N.__setitem__(k, {'value': clean(v), 'how': how})
    r6 = lambda a, d=6: [round(float(v), d) for v in np.asarray(a).ravel()]
    vocab = json.load(open(os.path.join(HERE, 'runs/vocab.json'))); ix = {w: i for i, w in enumerate(vocab)}
    info = json.load(open(os.path.join(HERE, 'runs/data.json')))
    C, Y, S = prepare.load()['held']
    L = {f'{m}_seed{s}': np.load(os.path.join(DATA, f'data/losses_{m}_seed{s}.npy')).astype(np.float64) for m in ('grown', 'rival') for s in SEEDS}
    logs = {k: json.load(open(os.path.join(HERE, f'runs/{k}.json'))) for k in L}
    P = load_model('grown_seed0'); Ws = [P['W1'], P['W2']]
    put('grown.shapes', {k: list(P[k].shape) for k in ('E', 'W1', 'W2')}, 'embedding table, hidden layer, output layer; no biases')
    put('grown.parameters', sum(P[k].size for k in ('E', 'W1', 'W2')), '2000 x 32 + 128 x 128 + 2000 x 128')
    put('grown_rival.parameters', logs['rival_seed0']['parameters'], 'the same with 160 hidden units: 2000 x 32 + 160 x 128 + 2000 x 160')
    put('grown.yardsticks', info['held_out_loss_of_simple_guesses'], 'prepare.py: held-out loss, nats per word, of three guesses that need no training')
    lg, lr = np.array([L[f'grown_seed{s}'].mean() for s in SEEDS]), np.array([L[f'rival_seed{s}'].mean() for s in SEEDS])
    put('grown.held_out_loss', lg, 'mean of the per-word losses over all held-out words, seeds 0 to 4, nats per word')
    put('grown_rival.held_out_loss', lr, 'the same for the rival')
    for n, v in (('grown', lg), ('grown_rival', lr)):
        put(n + '.held_out_loss_mean', v.mean(), 'mean over the five seeds'); put(n + '.held_out_loss_sd', v.std(ddof=1), 'standard deviation over the five seeds (n - 1)')
    put('grown.held_out_at_start', logs['grown_seed0']['held_out_at_start'], 'seed 0 before training; ln 2000 = 7.601')
    d = lg - lr; put('grown_rival.gain_by_seed', d, 'grown minus rival held-out loss, same seed'); put('grown_rival.gain_mean', d.mean(), 'mean over seeds'); put('grown_rival.gain_se', d.std(ddof=1) / 5 ** .5, 'sd of the five gains / sqrt 5')
    g = L['grown_seed0'] - L['rival_seed0']; n = len(g); ns = S.max() + 1; cnt = np.bincount(S)
    put('grown_rival.per_word_gain_seed0', {'mean': g.mean(), 'sd': g.std(ddof=1), 'words': n, 'standard_error_if_words_were_independent': g.std(ddof=1) / n ** .5}, 'paired differences, one per held-out word, seed 0')
    resid = np.bincount(S, g) - g.mean() * cnt
    put('grown_rival.per_word_gain_seed0_error_by_story', np.sqrt((resid ** 2).sum() * ns / (ns - 1)) / n, 'standard error of the same mean when whole stories, not words, are the independent units (cluster formula)')
    put('grown_rival.words_for_80_percent_power', ((1.959964 + .841621) * g.std(ddof=1) / g.mean()) ** 2, 'paired, 5% two-sided, words treated as independent')
    un = np.sqrt(L['grown_seed0'].var(ddof=1) + L['rival_seed0'].var(ddof=1)); put('grown_rival.words_for_80_percent_power_unpaired', ((1.959964 + .841621) * un / g.mean()) ** 2, 'the same if the two models were scored on different words, words per model')
    put('grown.per_word_loss', {'mean': L['grown_seed0'].mean(), 'median': np.median(L['grown_seed0']), 'sd': L['grown_seed0'].std(ddof=1), 'largest': L['grown_seed0'].max()}, 'the spread of one word\'s loss, seed 0, nats')
    put('grown.perplexity', np.exp(lg[0]), 'e to the held-out loss, seed 0')
    json.dump({'note': 'held-out stories: words in each story and the summed loss of each model on it (nats); per-word losses are in ~/kb_data/math/world/data/losses_<name>.npy',
               'words': cnt.tolist(), 'loss_sum': {k: r6(np.bincount(S, v), 3) for k, v in L.items()}}, open(os.path.join(HERE, 'runs/held_out_by_story.json'), 'w'), separators=(',', ':'))
    # one pass over the held-out words for calibration (scores kept only as what the figures need)
    top, hit, q_sat, T_grid = [], [], [], np.round(np.arange(.7, 1.51, .05), 2); nll = np.zeros(len(T_grid)); ent = 0.0
    for i in range(0, n, 8192):
        Z, _ = forward(embed(P['E'], C[i:i + 8192]), Ws); y = Y[i:i + 8192]; q = softmax(Z); top.append(q.max(1)); hit.append(q.argmax(1) == y); ent += -(q * np.log(q + 1e-300)).sum()
        for j, T in enumerate(T_grid): nll[j] -= log_softmax(Z / T)[np.arange(len(y)), y].sum()
    top, hit = np.concatenate(top), np.concatenate(hit); b = np.minimum((top * 10).astype(int), 9)
    cal = [{'from': k / 10, 'words': int((b == k).sum()), 'confidence': float(top[b == k].mean()) if (b == k).any() else None, 'accuracy': float(hit[b == k].mean()) if (b == k).any() else None} for k in range(10)]
    put('grown.accuracy', hit.mean(), 'share of held-out words where the likeliest word is right, seed 0'); put('grown.calibration', cal, 'ten bins of the largest probability: words, average probability, share right')
    put('grown.calibration_error', sum(c['words'] * abs(c['confidence'] - c['accuracy']) for c in cal if c['words']) / n, 'ECE over those ten bins')
    put('grown.average_entropy', ent / n, 'average entropy of its predictions: the loss it expects of itself')
    put('grown.loss_by_temperature', {'T': T_grid, 'loss': nll / n}, 'held-out loss with the scores divided by T')
    # predictions
    ctx = ['the cat and the', 'the little dog', 'they all', 'once upon a', 'the cat', 'lily was very', 'he wanted to', 'she sat on the']
    pred = {}
    for c in ctx:
        ids = ([0] * 4 + [ix[w] for w in c.split()])[-4:]; Z, _ = forward(embed(P['E'], np.array([ids])), Ws); q = softmax(Z)[0]; o = np.argsort(-q)[:8]
        pred[c] = {'top': [[vocab[i], round(float(q[i]), 5)] for i in o], 'cat, dog, sat': r6(q[[ix['cat'], ix['dog'], ix['sat']]])}
    put('grown.predictions', pred, 'the eight likeliest next words (seed 0) after a few words at the start of a story')
    # embeddings
    E = P['E']; U = E / np.linalg.norm(E, axis=1, keepdims=True); near = {}
    for w in ('cat', 'dog', 'sat', 'mom', 'red', 'happy', 'he', 'two', 'park', 'ran'):
        c = U @ U[ix[w]]; o = np.argsort(-c)[1:7]; near[w] = [[vocab[i], round(float(c[i]), 4)] for i in o]
    put('grown.nearest_words', near, 'largest cosine similarity among all 2,000 word vectors, seed 0')
    put('grown.cosines', {a + ' ' + z: float(U[ix[a]] @ U[ix[z]]) for a, z in (('cat', 'dog'), ('cat', 'sat'), ('dog', 'sat'), ('mom', 'dad'), ('happy', 'sad'))}, 'cosine similarity of word vectors, seed 0')
    U0 = P['E_start'] / np.linalg.norm(P['E_start'], axis=1, keepdims=True); iu = np.triu_indices(500, 1); c0, c1 = (U0[:500] @ U0[:500].T)[iu], (U[:500] @ U[:500].T)[iu]
    put('grown.cosine_spread', {'random start': c0.std(), 'theory 1/sqrt(32)': 32 ** -.5, 'trained': c1.std()}, 'sd of the cosine over all pairs of the 500 commonest words')
    sv = {k: np.linalg.svd(P[k], compute_uv=False) for k in ('E', 'W1', 'W2', 'E_start', 'W1_start', 'W2_start')}
    put('grown.singular_values', {k: [float(f'{x:.5g}') for x in v] for k, v in sv.items()}, 'numpy svd, seed 0, before (_start) and after training')
    put('grown.directions_for_90_percent', {k: int(np.searchsorted(np.cumsum(v ** 2) / (v ** 2).sum(), .9) + 1) for k, v in sv.items()}, 'how many singular values hold 90% of the sum of squares')
    keep = {}
    sub = np.arange(0, n, 9)
    for k in ('W1', 'W2'):
        Us, s_, Vh = np.linalg.svd(P[k], full_matrices=False); keep[k] = {}
        for r in (128, 96, 64, 48, 32, 16, 8, 4):
            A = (Us[:, :r] * s_[:r]) @ Vh[:r]; Z, _ = forward(embed(E, C[sub]), [A, Ws[1]] if k == 'W1' else [Ws[0], A]); keep[k][str(r)] = float(-log_softmax(Z)[np.arange(len(sub)), Y[sub]].mean())
    put('grown.loss_when_truncated', keep, f'held-out loss (every 9th word, {len(sub)} words) when one matrix is replaced by its best rank-r copy')
    H = relu(embed(E, C[sub]) @ P['W1'].T); put('grown.hidden_units_off', float((H == 0).mean()), 'share of hidden values that ReLU sets to zero on the same words')
    # figure data
    common = ['cat', 'dog', 'bird', 'bear', 'fish', 'rabbit', 'boy', 'girl', 'mom', 'dad', 'man', 'lady', 'sat', 'ran', 'went', 'jumped', 'walked', 'looked', 'said', 'asked', 'red', 'blue', 'green', 'yellow', 'big', 'small', 'little', 'tiny', 'happy', 'sad', 'scared', 'angry', 'park', 'house', 'garden', 'forest', 'one', 'two', 'three', 'he', 'she', 'they', 'it', 'lily', 'tim', 'ben', 'sue']
    ew = [w for w in common if w in ix]; M = E[[ix[w] for w in ew]]; Mc = M - M.mean(0); Uu, s_, Vh = np.linalg.svd(Mc, full_matrices=False); sg = np.sign(Vh[np.arange(2), np.abs(Vh[:2]).argmax(1)]); XY = Uu[:, :2] * s_[:2] * sg
    put('grown.map_of_words_share', (s_[:2] ** 2).sum() / (s_ ** 2).sum(), f'share of the variance of the {len(ew)} plotted word vectors that the two PCA directions keep')
    fig = {'words': [[w, round(float(a), 3), round(float(c), 3)] for w, (a, c) in zip(ew, XY)], 'curves': {k: [[p['step'], p['train'], p['held_out']] for p in logs[k]['curve']] for k in logs},
           'calibration': N['grown.calibration']['value'], 'singular': N['grown.singular_values']['value'], 'yardsticks': N['grown.yardsticks']['value'], 'predictions': pred,
           'loss_histogram': {'bin_width': .5, 'words': np.bincount(np.minimum((L['grown_seed0'] / .5).astype(int), 39), minlength=40).tolist()},
           'E_small': {'words': ew[:20], 'M': [r6(E[ix[w]], 2) for w in ew[:20]]}, 'truncated': keep}
    open(os.path.join(HERE, 'grown_fig.js'), 'w').write('// written by build_numbers.py from the grown model (seed 0 unless named); do not edit\nwindow.MW_GROWN=' + json.dumps(clean(fig), separators=(',', ':')) + ';\n')
    return N


if __name__ == '__main__':
    out = {'about': 'Canonical numbers of the Math course\'s running world. Written by build_numbers.py; quote from here, round to 3 decimals in prose. by_hand is recomputed by NumPy, world.js and PyTorch (check_world.py).',
           'by_hand': {k: {'value': clean(v), 'how': h} for k, (v, h) in numbers().items()}, 'grown': grown()}
    s = json.dumps(out, indent=1, ensure_ascii=False)
    import re
    s = re.sub(r'\[\s+((?:-?[\d.e+-]+,?\s*)+)\]', lambda m: '[' + ' '.join(m.group(1).split()) + ']', s)    # number lists on one line
    open(os.path.join(HERE, 'numbers.json'), 'w').write(s + '\n'); print('numbers.json', len(s), 'bytes,', len(out['by_hand']), '+', len(out['grown']), 'keys')
