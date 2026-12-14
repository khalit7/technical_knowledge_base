"""Every number the page labels derived or recomputed, into inputs/derived.json (build.sh runs it first).

Exact integer and Decimal arithmetic only (page hashes must not depend on the Python version):
  ntt    the article's first figure: 1234 x 5678 by an 8-point number-theoretic transform mod 337, root 85
  rec    the article's recovery of direction 123 from the d = 5 centre wires: coefficients of 1/2 (c1 + c2 + c3 - c*)
  gad    slice-call accounting of the gadget, from David Harvey's note (20 Oct 2026, sections 7.5 and 7.6):
           one shear ("baby program"):  W h - 2|T| + 2(h^2 + h)              slice calls, W = 2|T| + |P| + h + 1
           three shears in a cube:       W h^3 - |T|^2 (2|T| - 6 h (h + 1))   slice calls, W = 2|T|^3 + 3|T|^2 (|P| + h + 1)
         with |T| = C(h,3) and |P| = |T| (C(h-3,3) + 3(h-3)); by Harvey's amplification argument (section 6) a gadget
         that uses s < W m slice calls on m = h^3 axes gives exponent alpha = log(s/W) / log m, so kappa = 1 - alpha.
  gal    how large n must be before a saving of (log2 n)^kappa reaches a factor of 2 (constants ignored): log2 log2 n = 1/kappa
"""
import json, os
from math import comb
from decimal import Decimal, getcontext, ROUND_HALF_UP
getcontext().prec = 60
HERE = os.path.dirname(os.path.abspath(__file__))


def q(x, nd):  # Decimal rounded half-up to nd significant places after the point, as a string
    return str(Decimal(x).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def sig(x, n=3):  # n significant figures, scientific notation string
    x = Decimal(x)
    if x == 0: return '0'
    e = x.adjusted()
    m = (x.scaleb(-e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10: m, e = m / 10, e + 1
    return '%se%d' % (m, e)


# ---- the NTT figure ----
P, G, L = 337, 85, 8
assert pow(G, 8, P) == 1 and pow(G, 4, P) != 1  # 85 has order 8 mod 337


def ntt(a, g):
    return [sum(a[j] * pow(g, i * j, P) for j in range(L)) % P for i in range(L)]


a = [4, 3, 2, 1, 0, 0, 0, 0]; b = [8, 7, 6, 5, 0, 0, 0, 0]  # low digit first
A, B = ntt(a, G), ntt(b, G)
C = [x * y % P for x, y in zip(A, B)]
ginv, linv = pow(G, P - 2, P), pow(L, P - 2, P)
conv = [x * linv % P for x in ntt(C, ginv)]
assert conv == [sum(a[j] * b[i - j] for j in range(i + 1)) for i in range(L)]
digits, carry, steps = [], 0, []
for c in conv:
    v = c + carry; digits.append(v % 10); steps.append([c, carry, v % 10]); carry = v // 10
assert carry == 0 and int(''.join(map(str, digits[::-1]))) == 1234 * 5678 == 7006652
assert 4 * 9 ** 2 < P < 8 * 9 ** 2  # the article's rule w (b-1)^2 < m holds for its w = 4 digits (324 < 337), the 8 wires being zero padding for the product
ntt_out = {'p': P, 'g': G, 'ginv': ginv, 'linv': linv, 'a': a, 'b': b, 'A': A, 'B': B, 'C': C, 'conv': conv, 'carry': steps, 'product': 7006652}

# ---- recovering direction 123 for d = 5 ----
d = 5
dirs = [t for t in __import__('itertools').combinations(range(1, d + 1), 3)]
S = (1, 2, 3)
member = {('c%d' % k): [1 if k in t else 0 for t in dirs] for k in range(1, d + 1)}
member['c*'] = [1] * len(dirs)
coef2 = [member['c1'][i] + member['c2'][i] + member['c3'][i] - member['c*'][i] for i in range(len(dirs))]  # = |T n S| - 1
assert coef2 == [len(set(t) & set(S)) - 1 for t in dirs]
sides = [len(set(t) & set(S)) for t in dirs]
rec = {'dirs': [''.join(map(str, t)) for t in dirs], 'member': member, 'twice': coef2, 'inter': sides}

# ---- gadget accounting ----
gad = []
for h in range(8, 61):
    T = comb(h, 3); Pp = T * (comb(h - 3, 3) + 3 * (h - 3))
    Wb = 2 * T + Pp + h + 1; sb = Wb * h - 2 * T + 2 * (h * h + h)
    W = 2 * T ** 3 + 3 * T ** 2 * (Pp + h + 1); m = h ** 3
    s = W * m - T ** 2 * (2 * T - 6 * h * (h + 1))
    row = {'h': h, 'T': T, 'P': Pp, 'baby_saved': 2 * T, 'baby_lost': 2 * (h * h + h), 'Wb': Wb, 'sb': sb,
           'main_saved': 2 * T ** 3, 'main_lost': 6 * h * (h + 1) * T ** 2, 'W': W, 'm': m, 's': s,
           'axes_digits': int((Decimal(m) * Decimal(2).log10()).to_integral_value(rounding='ROUND_FLOOR')) + 1}
    if s < W * m:
        frac = Decimal(W * m - s) / Decimal(W * m)
        alpha = (Decimal(s) / Decimal(W)).ln() / Decimal(m).ln()
        kap = 1 - alpha
        row.update(frac=sig(frac), kappa=sig(kap), log2kappa=q(kap.ln() / Decimal(2).ln(), 2))
    gad.append(row)
baby_x = min(r['h'] for r in gad if r['baby_saved'] > r['baby_lost'])
main_x = min(r['h'] for r in gad if r['s'] < r['W'] * r['m'])
best = max((r for r in gad if 'kappa' in r), key=lambda r: Decimal(r['kappa']))
assert baby_x == 10 and main_x == 22

# ---- how big n must be for a factor of 2 ----
K = [('OpenAI, 23 Sept 2026 (the paper the article explains)', Decimal(2) ** -182),
     ('Cui, Liu and Woodruff, Oct 2026 (paper and Lean)', Decimal(2) ** -46),
     ('the gadget alone at its best h, Boolean count (derived here)', Decimal(best['kappa'])),
     ('community repository, conditional (CrocSwap, read 14 Dec 2026)', Decimal('0.00363005817'))]
gal = []
for name, k in K:
    ll = 1 / k  # log2 log2 n
    gal.append({'who': name, 'kappa': sig(k), 'log2log2n': sig(ll), 'digits_of_log2n': int((ll * Decimal(2).log10()).to_integral_value(rounding='ROUND_FLOOR')) + 1})

out = {'ntt': ntt_out, 'rec': rec, 'gad': gad, 'baby_x': baby_x, 'main_x': main_x,
       'best': {'h': best['h'], 'kappa': best['kappa'], 'log2kappa': best['log2kappa'], 'frac': best['frac']},
       'h22': {k: gad[22 - 8][k] for k in ('m', 'W', 'frac', 'kappa', 'log2kappa', 'axes_digits')},
       'gal': gal, 'ecc': {'b': 256, 'rho': 128, 'third': q(Decimal(256) / 3, 1), 'gain': q(Decimal(256) / 6, 1)}}
json.dump(out, open(os.path.join(HERE, 'inputs', 'derived.json'), 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('baby_x', 'main_x', 'best', 'h22', 'gal', 'ecc')}, indent=1))
print('NTT A', A, 'B', B, 'C', C, 'conv', conv)
