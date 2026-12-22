"""The lesson's runs (Reading tab). CPU, one thread, ~/kb_data/mlf/venv/bin/python (torch 2.16.0, scikit-learn 1.10.0).
    CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 python -B compute.py words|memory|longer|far|hold|slopes|digits|order|weights|wider|search|copying|falling|patient|roads|figs|blocks   -> out/<name>.json
words    counts, neighbours, RNN and LSTM on the words of the inbox, ten starts, each on its own messages (1 min)
memory   the first word is the answer, then n filler words: five networks, ten starts, every start with its own messages (5 min)
longer   the three that failed, with five times as many passes (10 min)
far      the two that did not, with 200 and 400 filler words (10 min)
hold     the plain network trained on 1 to 10 filler words and asked after up to 1,000
slopes   the slope at every word of a sentence of 1 + 40, before training, in 64-bit numbers
digits   copying 6 to 20 digits through one list, and with a look back: ten starts (model/train_seq2seq.py; about 15 min)
order    attention alone on the words of the inbox, with and without places (3 min)
weights  where the look back looks
wider    a longer list for the digits
search   the memory test after an equal search: four step sizes, up to 80 passes, stopped on a validation set, ten starts, five networks (search 20 40: one file per distance; about 2 hours in all)
copying  the digits with four times the steps: one list of 32, one of 64, and the look back, ten starts (about 80 min)
falling  the same with a step size that falls from 0.01 to 0.0002 along a cosine: what the lesson prints (falling 10: ten processes, about 20 min)
patient  the plain network at 80 fillers with step size 0.0003 and up to 300 passes instead of 80, the same ten starts
roads    an untrained LSTM's slope at 40 fillers with the road through the state cut, and with both roads
figs     parts/22_js_sm_data.js, the numbers the figures draw
blocks   runs build_it.py and keeps its real output"""
import json, math, os, sys
os.environ.setdefault('CUDA_VISIBLE_DEVICES', ''); os.environ.setdefault('OMP_NUM_THREADS', '1')
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, '../../src/world'); sys.path[:0] = [W, os.path.join(H, 'model')]; sys.dont_write_bytecode = True
import numpy as np, torch
from torch import nn
from torch.nn import functional as F
from words import *
torch.set_num_threads(1); V = vocabulary(); D = len(V); STARTS = range(10); FAR = (5, 10, 20, 40, 80)


class Reader(nn.Module):
    """A list of 16 numbers per word, a recurrent layer with a state of 32, a score from the last state. look: attention over all states, asked by the last one."""
    def __init__(s, kind, keep=None, look=False, eye=False, d=16, h=32):
        super().__init__(); s.e = nn.Embedding(D, d, padding_idx=0); s.r = (nn.RNN if kind == 'RNN' else nn.LSTM)(d, h, batch_first=True); s.look = look; s.o = nn.Linear(2 * h if look else h, 1)
        if look: s.q = nn.Linear(h, h)
        if eye:                                                     # the idea of Le, Jaitly and Hinton (2015), here with tanh: the state is handed on as it is
            with torch.no_grad(): nn.init.eye_(s.r.weight_hh_l0); s.r.bias_ih_l0.zero_(); s.r.bias_hh_l0.zero_()
        if keep is not None:                                        # start the keep gate at sigmoid(keep): PyTorch adds two bases
            with torch.no_grad(): s.r.bias_ih_l0[h:2 * h] = 0.; s.r.bias_hh_l0[h:2 * h] = keep

    def states(s, x, n):
        S = s.r(x)[0]; last = S[torch.arange(len(S)), n]
        if not s.look: return s.o(last)[:, 0], None
        z = (S @ s.q(last)[:, :, None])[:, :, 0]; z = z.masked_fill(torch.arange(S.shape[1]) > n[:, None], -1e9); a = z.softmax(1); return s.o(torch.cat([(a[:, :, None] * S).sum(1), last], 1))[:, 0], a

    def forward(s, E): return s.states(s.e(E), (E > 0).sum(1) - 1)[0]


def fit(m, E, y, passes, lr=5e-3, batch=64):
    y = torch.as_tensor(y, dtype=torch.float32); o = torch.optim.Adam(m.parameters(), lr)
    for _ in range(passes):
        for i in torch.randperm(len(E)).split(batch): o.zero_grad(); F.binary_cross_entropy_with_logits(m(E[i]), y[i]).backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step()
    return m


@torch.no_grad()
def right(m, E, y): return ((m(E) > 0).numpy().astype(int) == y)


def slopes(m, E):
    """size of the slope at each word's list, 64-bit, averaged over the messages; every message has the same length"""
    import copy
    m = copy.deepcopy(m).double(); x = m.e(E).detach().requires_grad_(); m.states(x, (E > 0).sum(1) - 1)[0].sum().backward(); return x.grad.norm(dim=2).mean(0).numpy()


def save(name, d): json.dump(d, open(os.path.join(H, 'out', name + '.json'), 'w'), indent=1); print(name, 'written')


def words():
    from sklearn.linear_model import LogisticRegression
    two = lambda T: [{a + ' ' + b for a, b in zip(t.split(), t.split()[1:])} for t in T]; R = {}; info = []; N = named_pairs(); Nt = [t for p in N for t in p]
    for s in STARTS:
        M, G = make_messages(4000, seed=s), make_messages(2000, seed=1000 + s); tx, gx = [m['text'] for m in M], [m['text'] for m in G]; y, t = (np.array([m['urgent'] for m in q]) for q in (M, G)); kind = np.array([m['kind'] for m in G]); new = ~np.isin(gx, list(set(tx)))
        E, Q, Z = (torch.as_tensor(encode(q)) for q in (tx, gx, Nt)); P = {}; b = LogisticRegression(max_iter=2000).fit(bag(E.numpy(), D), y); P['counts'] = b.predict(bag(Q.numpy(), D)) == t, b.predict(bag(Z.numpy(), D))
        ix = sorted(set().union(*two(tx))); B = lambda T: np.array([[p in q for p in ix] for q in two(T)], float); b = LogisticRegression(C=10, max_iter=2000).fit(B(tx), y); P['neighbours'] = b.predict(B(gx)) == t, b.predict(B(Nt))
        for k in ('RNN', 'LSTM'): torch.manual_seed(s); m = fit(Reader(k), E, y, 12); P[k] = right(m, Q, t), (m(Z) > 0).numpy().astype(int)
        for k, (g, q) in P.items(): R.setdefault(k, []).append([float(g.mean()), *[float(g[kind == j].mean()) for j in ('easy', 'twin', 'history')], float(g[new].mean()), int(((q[::2] == 1) & (q[1::2] == 0)).sum())])
        info.append([float(new.mean()), len(set(tx)), len(ix)]); print(s, {k: v[-1] for k, v in R.items()}, info[-1], flush=True)
    save('words', dict(columns=['all', 'easy', 'twin', 'history', 'texts not in the training messages', 'named twins both right, of 8'], runs=R, info_columns=['share of new texts', 'different training texts', 'different neighbour pairs'], info=info, vocabulary=D - 1))


KINDS = {'plain': dict(kind='RNN'), 'LSTM, PyTorch': dict(kind='LSTM'), 'LSTM, keep 0.73': dict(kind='LSTM', keep=1.), 'LSTM, keep 0.98': dict(kind='LSTM', keep=4.), 'plain with a look back': dict(kind='RNN', look=True)}


def one(name, n, s, passes=8):
    M, G = make_long(1500, n, 2 * s), make_long(500, n, 2 * s + 1); E, Q = (torch.as_tensor(encode([m['text'] for m in q])) for q in (M, G)); y, t = (np.array([m['urgent'] for m in q]) for q in (M, G))
    torch.manual_seed(s); m = Reader(**KINDS[name]); g = slopes(m, Q[:64]); fit(m, E, y, passes); r = [float(right(m, Q, t).mean()), float(g[0] / g[-1])]
    if m.look: r.append(float(m.states(m.e(Q), (Q > 0).sum(1) - 1)[1][:, 0].detach().mean()))
    return r


def memory(name='memory', passes=8, far=FAR, kinds=KINDS):
    out = {'columns': ['share right', 'slope at the first word over slope at the last, before training', 'weight on the first word (look back)'], 'passes': passes, 'far': 'filler words after the first word'}
    for k in kinds:
        for n in far: out.setdefault(k, {})[str(n)] = [one(k, n, s, passes) for s in STARTS]; print(k, n, [round(r[0], 2) for r in out[k][str(n)]], '%.1e' % np.mean([r[1] for r in out[k][str(n)]]), flush=True)
    save(name, out)


SEARCH = {**{k: KINDS[k] for k in list(KINDS)[:4]}, 'plain, identity start': dict(kind='RNN', eye=True)}; STEPS = (.0003, .001, .003, .005)


def search(passes=80, lrs=STEPS, kinds=None, name='search'):
    """Every network gets the same tries: each step size, ten starts, at most 80 passes, stopped when all 500 validation messages are right (else the pass with the best validation). Afterwards the step size with the most learned runs on validation is taken for each network and distance; the test set is never used to choose."""
    for n in map(int, sys.argv[2:] or [80]):
        out = dict(fillers=n, passes=passes, columns=['right on validation', 'right on test', 'pass kept', 'slope at the first word over the last: before training, then after every fourth pass and the last'], runs={})
        for k, kw in SEARCH.items():
            if kinds and k not in kinds: continue
            for lr in lrs:
                for s in STARTS:
                    (E, y), (A, ya), (Q, t) = ((torch.as_tensor(encode([m['text'] for m in q])), np.array([m['urgent'] for m in q])) for q in (make_long(1500, n, 2 * s), make_long(500, n, 90000 + s), make_long(500, n, 2 * s + 1)))
                    torch.manual_seed(s); m = Reader(**kw); o = torch.optim.Adam(m.parameters(), lr); Y = torch.as_tensor(y, dtype=torch.float32); ratio = lambda: (lambda g: float(f'{g[0] / g[-1]:.3g}'))(slopes(m, Q[:32])); R = [ratio()]; best = (-1, 0, 0)
                    for p in range(1, passes + 1):
                        for i in torch.randperm(len(E)).split(64): o.zero_grad(); F.binary_cross_entropy_with_logits(m(E[i]), Y[i]).backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step()
                        v = float(right(m, A, ya).mean())
                        if v > best[0]: best = (v, float(right(m, Q, t).mean()), p)
                        if p % 4 == 0 or v == 1: R.append(ratio())
                        if v == 1: break
                    out['runs'].setdefault(k, {}).setdefault(str(lr), []).append([*best, R])
                r = out['runs'][k][str(lr)]; print(n, k, lr, sum(q[0] == 1 for q in r), 'test', [round(q[1], 3) for q in r], 'pass', [q[2] for q in r], flush=True)
        save(f'{name}_{n}', out)


def copying():
    import train_seq2seq as T; torch.set_num_threads(1); T.STEPS = 24000; L = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26]; out = dict(lengths=L, steps=T.STEPS, what='share of whole numbers right')
    for name, att, h in (('one list', False, 32), ('look back', True, 32), ('one list of 64', False, 64)):
        T.H = h
        for s in STARTS: m, _ = T.train(att, s); out.setdefault(name, []).append([T.evaluate(m, n)[1] for n in L]); print(name, s, out[name][-1], flush=True)
        save('copying', out)


def patient(): search(300, (.0003,), ('plain',), 'patient')


def roads():
    """the LSTM written out; cut: the state that goes into the gates and the new content passes no slope back"""
    Q = torch.as_tensor(encode([m['text'] for m in make_long(64, 40, 1)])); out = {'columns': ['through the memory only', 'both roads'], 'what': 'slope at the first word over the last, before training, 40 fillers, ten starts'}
    for k in ('LSTM, PyTorch', 'LSTM, keep 0.73', 'LSTM, keep 0.98'):
        for s in STARTS:
            torch.manual_seed(s); m = Reader(**KINDS[k]).double(); r = []
            for cut in (True, False):
                x = m.e(Q).detach().requires_grad_(); h = c = torch.zeros(len(Q), 32).double()
                for t in range(x.shape[1]):
                    i, f, g, o = (x[:, t] @ m.r.weight_ih_l0.T + (h.detach() if cut else h) @ m.r.weight_hh_l0.T + m.r.bias_ih_l0 + m.r.bias_hh_l0).chunk(4, 1); c = f.sigmoid() * c + i.sigmoid() * g.tanh(); h = o.sigmoid() * c.tanh()
                if not cut: assert torch.allclose(h, m.r(x)[0][:, -1])
                m.o(h).sum().backward(); n = x.grad.norm(dim=2).mean(0); r.append(float(n[0] / n[-1]))
            out.setdefault(k, []).append(r)
        print(k, ['%.1e' % v for v in np.exp(np.log(out[k]).mean(0))], flush=True)
    save('roads', out)


LENGTHS = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26]


def fall_one(job):
    """model/train_seq2seq.py's training with 24,000 steps and a falling step size"""
    import train_seq2seq as T; torch.set_num_threads(1); att, h, s = job; T.H = h; n = 24000; torch.manual_seed(s); g = torch.Generator().manual_seed(500 + s); m = T.S2S(att); o = torch.optim.Adam(m.parameters(), 1e-2)
    for i in range(n):
        for p in o.param_groups: p['lr'] = 2e-4 + (1e-2 - 2e-4) * (1 + math.cos(math.pi * i / n)) / 2
        x, yi, yo = T.batch(int(torch.randint(T.LMIN, T.LMAX + 1, (1,), generator=g)), T.BATCH, g); l = F.cross_entropy(m(x, yi).reshape(-1, T.V), yo.reshape(-1)); o.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step()
    r = [T.evaluate(m, k)[1] for k in LENGTHS]; print(job, r, flush=True); return r


def falling():
    import multiprocessing as mp
    J = [(a, h, s) for a, h in ((False, 32), (False, 64), (True, 32)) for s in STARTS]
    with mp.get_context('spawn').Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 1) as p: R = p.map(fall_one, J, chunksize=1)
    save('falling', dict(lengths=LENGTHS, steps=24000, step_size='0.01 to 0.0002 along a cosine', what='share of whole numbers right', **{'one list': R[:10], 'one list of 64': R[10:20], 'look back': R[20:]}))


def longer(): memory('longer', 40, (40, 80), list(KINDS)[:3])


def far(): memory('far', 8, (200, 400), list(KINDS)[3:])


def hold():
    far = [5, 10, 20, 40, 80, 200, 1000]; out = {'fillers asked': far, 'trained on': '1 to 10 filler words, another number for each batch of 64, 800 steps', 'runs': []}; ix = {w: i for i, w in enumerate(V)}; fl = np.array([ix[w] for w in FILLER]); ans = np.array([ix['calm'], ix['urgent']])
    def make(n, k, r): u = r.integers(0, 2, k); return torch.as_tensor(np.concatenate([ans[u][:, None], fl[r.integers(0, len(fl), (k, n))]], 1)), u
    for s in STARTS:
        torch.manual_seed(s); r = np.random.default_rng([23, s]); m = Reader('RNN'); o = torch.optim.Adam(m.parameters(), 5e-3)
        for _ in range(800): E, u = make(int(r.integers(1, 11)), 64, r); o.zero_grad(); F.binary_cross_entropy_with_logits(m(E), torch.as_tensor(u, dtype=torch.float32)).backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.); o.step()
        T = [make(n, 500, r) for n in far]; out['runs'].append([float(right(m, E, u).mean()) for E, u in T]); print(s, out['runs'][-1], flush=True)
        g = slopes(m, T[3][0][:64]); out.setdefault('slope, first over last, 40 fillers, after training', []).append(float(g[0] / g[-1]))
    save('hold', out)


def slopes_():
    Q = torch.as_tensor(encode([m['text'] for m in make_long(64, 40, 1)])); out = {}
    for k in KINDS:
        S = []
        for s in STARTS: torch.manual_seed(s); g = slopes(Reader(**KINDS[k]), Q); S.append(g / g[-1])
        S = np.array(S); out[k] = {'geometric mean': np.exp(np.log(S).mean(0)).tolist(), 'first over last': S[:, 0].tolist()}; print(k, '%.1e' % out[k]['geometric mean'][0], 'per word', round(out[k]['geometric mean'][0] ** (1 / 40), 3))
    save('slopes', out)


def digits():
    import train_seq2seq as T; torch.set_num_threads(1); L = [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26]; out = {'lengths': L, 'columns': ['digits right', 'whole number right']}; part = sys.argv[2] if len(sys.argv) > 2 else 'all'
    for name, att, rev in (('one list', False, False), ('look back', True, False), ('one list, reversed', False, True)):
        if part not in ('all', name): continue
        for s in STARTS: m, _ = T.train(att, s, rev); out.setdefault(name, []).append([T.evaluate(m, n)[:2] for n in L]); print(name, s, [e[1] for e in out[name][-1]], flush=True)
    save('digits' if part == 'all' else 'digits_' + part.replace(' ', '_').replace(',', ''), out)


class Look(nn.Module):
    """Attention alone: every word asks, every word answers, one bent layer, the average over the words, a score. places: a learned list per place is added to the word's list."""
    def __init__(s, places, d=32): super().__init__(); s.e = nn.Embedding(D, d, padding_idx=0); s.p = nn.Embedding(64, d) if places else None; s.q, s.k, s.v = (nn.Linear(d, d) for _ in 'qkv'); s.f = nn.Linear(d, 64); s.o = nn.Linear(64, 1)

    def forward(s, E):
        on = E > 0; x = s.e(E) + (s.p(torch.arange(E.shape[1])) if s.p else 0); a = (s.q(x) @ s.k(x).transpose(1, 2) / 32 ** .5).masked_fill(~on[:, None], -1e9).softmax(2); y = torch.relu(s.f(x + a @ s.v(x))); return s.o((y * on[:, :, None]).sum(1) / on.sum(1, keepdim=True))[:, 0]


def order():
    N = named_pairs(); Z = torch.as_tensor(encode([t for p in N for t in p])); out = {'columns': ['all', 'easy', 'twin', 'history', 'largest gap between the scores of two named twins']}
    for name, places in (('without places', False), ('with places', True)):
        for s in STARTS:
            M, G = make_messages(4000, seed=s), make_messages(2000, seed=1000 + s); E, Q = (torch.as_tensor(encode([m['text'] for m in q])) for q in (M, G)); y, t = (np.array([m['urgent'] for m in q]) for q in (M, G)); kind = np.array([m['kind'] for m in G])
            torch.manual_seed(s); m = fit(Look(places), E, y, 12); g = right(m, Q, t); z = m(Z).detach(); out.setdefault(name, []).append([float(g.mean()), *[float(g[kind == j].mean()) for j in ('easy', 'twin', 'history')], float((z[::2] - z[1::2]).abs().max())]); print(name, s, out[name][-1], flush=True)
    save('order', out)


def weights():
    """where the look back looks, by answer: 40 filler words, ten starts"""
    out = {'columns': ['weight on the first word when it was "urgent"', 'when it was "calm"', 'right']}
    for s in STARTS:
        M, G = make_long(1500, 40, 2 * s), make_long(500, 40, 2 * s + 1); E, Q = (torch.as_tensor(encode([m['text'] for m in q])) for q in (M, G)); y, t = (np.array([m['urgent'] for m in q]) for q in (M, G)); torch.manual_seed(s); m = fit(Reader('RNN', look=True), E, y, 8)
        with torch.no_grad(): a = m.states(m.e(Q), (Q > 0).sum(1) - 1)[1].numpy()
        out.setdefault('runs', []).append([float(a[t == 1, 0].mean()), float(a[t == 0, 0].mean()), float(right(m, Q, t).mean())]); out.setdefault('average weight by place, urgent then calm', []).append([[round(float(v), 4) for v in a[t == u].mean(0)] for u in (1, 0)]); print(s, out['runs'][-1], [[(i, round(float(v), 2)) for i, v in enumerate(a[t == u].mean(0)) if v > .1] for u in (1, 0)])
    save('weights', out)


def wider():
    """the one list with 64 and 128 numbers instead of 32, three starts"""
    import train_seq2seq as T; torch.set_num_threads(1); L = [6, 8, 10, 12, 14, 16, 18, 20]; out = {'lengths': L}
    for h in (64, 128):
        T.H = h
        for s in range(3): m, _ = T.train(False, s); out.setdefault(str(h), []).append([T.evaluate(m, n)[1] for n in L]); print(h, s, out[str(h)][-1], flush=True)
    save('wider', out)


def chosen(n, k):
    """the step size chosen on validation for a network at a distance (most runs with at least 99% of the validation messages right; a tie: fewer passes), and its ten runs"""
    R = json.load(open(os.path.join(H, 'out', f'search_{n}.json')))['runs'][k]; lr = max(R, key=lambda a: (sum(r[0] >= .99 for r in R[a]), -sum(r[2] for r in R[a]))); return lr, R[lr]


def blocks():
    import contextlib, io, re
    B = re.split(r'^# --- (\d+)\n', open(os.path.join(H, 'build_it.py')).read(), flags=re.M)[1:]; ns = {}; out = {}
    for n, c in zip(B[::2], B[1::2]):
        f = io.StringIO()
        with contextlib.redirect_stdout(f): exec(c, ns)
        out['b' + n] = dict(code=c, out=f.getvalue()); print(f.getvalue())
    save('blocks', out)


def figs():
    J = lambda f: json.load(open(os.path.join(H, 'out', f + '.json'))); r4 = lambda v: float(f'{v:.4g}'); S, M, W, O, N, X = map(J, ('slopes', 'memory', 'words', 'order', 'digits', 'falling')); kinds = list(KINDS)[:4]
    d = dict(slopes={k: [r4(v) for v in S[k]['geometric mean']] for k in kinds}, memory={k: {str(n): [r4(q[1]) for q in chosen(n, k)[1]] for n in (20, 40, 80, 200)} for k in SEARCH},
             words={**{k: [q[0] for q in W['runs'][k]] for k in ('counts', 'neighbours', 'RNN')}, **{k: [q[0] for q in O[k]] for k in ('without places', 'with places')}},
             neck={j: {n: [r[i] for r in X[k]] for i, n in enumerate(X['lengths'])} for j, k in (('32', 'one list'), ('64', 'one list of 64'), ('look', 'look back'))})
    open(os.path.join(H, 'parts/22_js_sm_data.js'), 'w').write('// Written by compute.py figs; do not edit by hand.\nwindow.SMD=' + json.dumps(d, separators=(',', ':')) + ';\n'); print('figs written')


if __name__ == '__main__': {**globals(), 'slopes': slopes_}[sys.argv[1]]()
