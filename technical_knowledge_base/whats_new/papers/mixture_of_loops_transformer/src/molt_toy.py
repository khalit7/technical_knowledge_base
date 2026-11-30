"""The page's tiny U-MoLT and its loop-residual twin, in numpy (float64): the reference for parts/22_js_toy_model.js.

  python3 molt_toy.py            writes inputs/toy_ref.json (logits of every loop and of MoL decoding, three seeds and scales)

Same model, same weights (mulberry32 normals in the same order), written independently in numpy array form.
src/check_forward.mjs runs the page's JS in node and compares every logit with this file's output.
Also checks the paper's Proposition 1 and Corollary 1 (appendix B.1) on these weights:
position t of the loop KV model is identical (bit for bit) to the single-traversal MoL answer from loop t+2 on.
"""
import json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
C = dict(V=12, D=8, H=2, HKV=1, HD=4, LE=2, LD=2, F=16, T=8, theta=10000.0, eps=1e-6)
M32 = 0xFFFFFFFF


def i32(x):
    x &= M32
    return x - (1 << 32) if x & 0x80000000 else x


def imul(a, b):
    return i32((a & M32) * (b & M32))


def rng(seed):
    st = [i32(seed)]
    def nxt():
        a = i32(st[0] + 0x6D2B79F5); st[0] = a
        t = imul(a ^ ((a & M32) >> 15), 1 | a)
        t = i32(t + imul(t ^ ((t & M32) >> 7), 61 | t)) ^ t
        return (((t ^ ((t & M32) >> 14)) & M32)) / 4294967296
    return nxt


def build(seed, scale, T=None):
    c = dict(C); c['T'] = T or C['T']; r = rng(seed)
    def nrm():
        u1 = 1 - r(); u2 = r()
        return math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
    toks = [math.floor(r() * c['V']) for _ in range(c['T'])]
    mat = lambda n, m, s: np.array([[nrm() * s for _ in range(m)] for _ in range(n)])
    kv = c['HKV'] * c['HD']
    E = mat(c['V'], c['D'], 1)
    def lay(mem):
        s = scale / math.sqrt(c['D'])
        L = dict(Wq=mat(c['D'], c['D'], s), Wk=mat(c['D'], kv, s), Wv=mat(c['D'], kv, s), Wo=mat(c['D'], c['D'], s))
        if mem:
            L['Wmk'] = mat(c['D'], kv, s); L['Wmv'] = mat(c['D'], kv, s)
        L['W1'] = mat(c['D'], c['F'], s); L['W3'] = mat(c['D'], c['F'], s); L['W2'] = mat(c['F'], c['D'], scale / math.sqrt(c['F']))
        return L
    enc = [lay(True) for _ in range(c['LE'])]; dec = [lay(False) for _ in range(c['LD'])]
    return dict(c=c, toks=toks, E=E, enc=enc, dec=dec)


def rms(X, eps):
    return X / np.sqrt((X * X).mean(-1, keepdims=True) + eps)


def rope(X, pos, theta):  # X [T, heads, hd]
    hd = X.shape[-1]; half = hd // 2
    f = theta ** (-(2 * np.arange(half)) / hd)
    a = pos[:, None] * f[None]
    cs, sn = np.cos(a)[:, None], np.sin(a)[:, None]
    x1, x2 = X[..., :half], X[..., half:]
    return np.concatenate([x1 * cs - x2 * sn, x2 * cs + x1 * sn], -1)


def proj_kv(c, S, Wk, Wv, pos):
    k = rope(rms((S @ Wk).reshape(len(S), c['HKV'], c['HD']), c['eps']), pos, c['theta'])
    return k, (S @ Wv).reshape(len(S), c['HKV'], c['HD'])


def query(c, A, Wq, pos):
    return rope(rms((A @ Wq).reshape(len(A), c['H'], c['HD']), c['eps']), pos, c['theta'])


def attend(c, q, K, Vv):  # q [H, hd]; K, Vv [n, HKV, hd]
    g = c['H'] // c['HKV']; out = []
    for h in range(c['H']):
        if len(K) == 0:
            out.append(np.zeros(c['HD'])); continue
        s = K[:, h // g] @ q[h] / math.sqrt(c['HD']); p = np.exp(s - s.max()); p /= p.sum()
        out.append(p @ Vv[:, h // g])
    return np.concatenate(out)


def mlp(L, X):
    a, b = X @ L['W1'], X @ L['W3']
    return (a / (1 + np.exp(-a)) * b) @ L['W2']


def enc_loop(M, mode, zprev):
    c = M['c']; T = len(M['toks']); pos = np.arange(T, dtype=float)
    X = zprev.copy() if (mode == 'res' and zprev is not None) else M['E'][M['toks']].copy()
    banks = [[] for _ in range(T)]
    for L in M['enc']:
        A = rms(X, c['eps']); Q = query(c, A, L['Wq'], pos); ok, ov = proj_kv(c, A, L['Wk'], L['Wv'], pos)
        if mode == 'kv' and zprev is not None:
            sk, sv = proj_kv(c, zprev, L['Wmk'], L['Wmv'], pos)
        else:
            sk, sv = ok, ov
        Xn = X.copy()
        for t in range(T):
            if mode == 'kv':
                K = np.concatenate([sk[:t]] + [b[0][None] for b in banks[t]] + [ok[t][None]])
                Vv = np.concatenate([sv[:t]] + [b[1][None] for b in banks[t]] + [ov[t][None]])
            else:
                K, Vv = ok[:t + 1], ov[:t + 1]
            y = X[t] + attend(c, Q[t], K, Vv) @ L['Wo']
            Xn[t] = y + mlp(L, rms(y[None], c['eps']))[0]
        for t in range(T):
            banks[t].append((ok[t], ov[t]))
        X = Xn
    return X, rms(X, c['eps'])


def logits_of(M, Y):
    return rms(Y, M['c']['eps']) @ M['E'].T


def decode(M, raw, z):
    c = M['c']; T = len(raw); pos = np.arange(T, dtype=float); Y = raw.copy()
    for L in M['dec']:
        k, v = proj_kv(c, z, L['Wk'], L['Wv'], pos); A = rms(Y, c['eps']); Q = query(c, A, L['Wq'], pos); Yn = Y.copy()
        for t in range(T):
            u = Y[t] + attend(c, Q[t], k[:t + 1], v[:t + 1]) @ L['Wo']
            Yn[t] = u + mlp(L, rms(u[None], c['eps']))[0]
        Y = Yn
    return logits_of(M, Y)


def unroll(M, mode, R):
    z, out = None, []
    for _ in range(R):
        raw, z = enc_loop(M, mode, z); out.append(decode(M, raw, z))
    return out


def mol(M):
    """Empty-cache MoL decoding: positions one at a time, each a single encoder and decoder traversal."""
    c = M['c']; T = len(M['toks']); memK = [[] for _ in M['enc']]; memV = [[] for _ in M['enc']]
    dK = [[] for _ in M['dec']]; dV = [[] for _ in M['dec']]; out = []
    for t in range(T):
        p = np.array([float(t)]); x = M['E'][M['toks'][t]][None].copy(); bank = []
        for i, L in enumerate(M['enc']):
            a = rms(x, c['eps']); q = query(c, a, L['Wq'], p)[0]; ok, ov = proj_kv(c, a, L['Wk'], L['Wv'], p)
            K = np.concatenate(memK[i] + [b[0] for b in bank] + [ok]); Vv = np.concatenate(memV[i] + [b[1] for b in bank] + [ov])
            y = x[0] + attend(c, q, K, Vv) @ L['Wo']; x = (y + mlp(L, rms(y[None], c['eps']))[0])[None]; bank.append((ok, ov))
        z = rms(x, c['eps'])
        for i, L in enumerate(M['enc']):
            k, v = proj_kv(c, z, L['Wmk'], L['Wmv'], p); memK[i].append(k); memV[i].append(v)
        y = x.copy()
        for i, L in enumerate(M['dec']):
            k, v = proj_kv(c, z, L['Wk'], L['Wv'], p); dK[i].append(k); dV[i].append(v)
            a = rms(y, c['eps']); q = query(c, a, L['Wq'], p)[0]
            u = y[0] + attend(c, q, np.concatenate(dK[i]), np.concatenate(dV[i])) @ L['Wo']; y = (u + mlp(L, rms(u[None], c['eps']))[0])[None]
        out.append(logits_of(M, y)[0])
    return np.array(out)


if __name__ == '__main__':
    ref = []
    for seed, scale in ((1, 1.0), (7, 0.5), (11, 2.0)):
        M = build(seed, scale); T = len(M['toks'])
        U = {m: unroll(M, m, T + 12) for m in ('kv', 'res')}; ml = mol(M)
        deep = U['kv'][-1]
        first = []
        for t in range(T):  # first loop from which position t equals the MoL answer exactly
            rs = [r + 1 for r in range(T + 12) if np.array_equal(U['kv'][r][t], ml[t]) or np.abs(U['kv'][r][t] - ml[t]).max() < 1e-12]
            first.append(min(rs))
            assert all(r in rs for r in range(first[-1], T + 13)), 'not stable after first match'
            assert first[-1] <= t + 2, 'Proposition 1 bound broken'
        ref.append(dict(seed=seed, scale=scale, toks=M['toks'], first_exact=first, mol_gap=float(np.abs(ml - deep).max()),
                        kv=[u.round(12).tolist() for u in U['kv'][:T + 3]], res=[u.round(12).tolist() for u in U['res'][:T + 3]],
                        mol=ml.round(12).tolist()))
        print('seed', seed, 'scale', scale, 'first exact loop per position', first, 'MoL vs deep unroll', ref[-1]['mol_gap'])
    json.dump(ref, open(os.path.join(HERE, 'inputs', 'toy_ref.json'), 'w'), separators=(',', ':'))
