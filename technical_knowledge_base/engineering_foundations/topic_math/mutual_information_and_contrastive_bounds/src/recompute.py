# Recompute the Advanced tab's numbers (copied from lesson 14's recompute.py: its sections 4, 5 and the mutual-information half of 11). Standard library only.
# usage: python3 src/recompute.py   (writes src/inputs/numbers.json; check_js.mjs and check_adv.mjs compare the page with it)
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}
def put(k, v, nd=4):
    OUT[k] = round(v, nd) if isinstance(v, float) else v
LN2 = math.log(2)
def H(p, base=2):
    return -sum(x * math.log(x, base) for x in p if x > 0)
def KL(p, q, base=2):
    return sum(a * math.log(a / b, base) for a, b in zip(p, q) if a > 0)
def softmax(z):
    m = max(z); e = [math.exp(v - m) for v in z]; s = sum(e); return [v / s for v in e]

p = softmax([2, 1, 0])                    # the tiny model read as a scorer

# ---- 4. joint, conditional, mutual information ----
J = [[0.4, 0.1], [0.1, 0.4]]
HXY = H([0.4, 0.1, 0.1, 0.4]); put('mi_HXY', HXY); put('mi_I', 2 - HXY); put('mi_HXgY', HXY - 1)
put('mi_HXY_terms', [round(2*0.4*-math.log2(0.4), 3), round(2*0.1*-math.log2(0.1), 3)])
put('mi_kl_form', KL([0.4, 0.1, 0.1, 0.4], [0.25] * 4))
put('mi_xsq', H([2/3, 1/3]))
# chain rule example on the weather: X = weather, Y = umbrella? use the 2x2 table above: H(X)+H(Y|X)
# data processing: X fair bit -> Y (flip 0.1) -> Z (flip 0.1)
put('dpi_IXY', 1 - H([0.9, 0.1])); put('dpi_flipXZ', 2 * 0.1 * 0.9); put('dpi_IXZ', 1 - H([0.18, 0.82]))

# ---- 5. InfoNCE ----
put('nce3_loss', -math.log(p[0])); put('nce3_bound', math.log(3) + math.log(p[0]))
p4 = math.exp(2) / (math.exp(2) + 3)
put('nce4_p', p4); put('nce4_loss', -math.log(p4)); put('nce4_bound', math.log(4) + math.log(p4)); put('nce4_bound_bits', (math.log(4) + math.log(p4)) / LN2)
put('ln4', math.log(4)); put('ln3', math.log(3))
put('clip_ceiling_nats', math.log(32768)); put('clip_ceiling_bits', math.log2(32768))

# seeded RNG shared with the page (mulberry32, as in the JavaScript)
def mulberry32(a):
    s = [a & 0xFFFFFFFF]
    def imul(x, y): return ((x & 0xFFFFFFFF) * (y & 0xFFFFFFFF)) & 0xFFFFFFFF
    def r():
        s[0] = (s[0] + 0x6D2B79F5) & 0xFFFFFFFF; a_ = s[0]
        t = imul(a_ ^ (a_ >> 15), 1 | a_)
        t = ((t + imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return r
def gauss(r):
    u1 = r(); u2 = r()
    return math.sqrt(-2 * math.log(1 - u1)) * math.cos(2 * math.pi * u2)
def infonce(rho, N, pairs=2048, seed=7):
    r = mulberry32(seed); c = math.sqrt(1 - rho * rho); tot = 0.0; cntb = 0
    for _ in range(max(1, pairs // N)):
        xs = []; ys = []
        for i in range(N):
            x = gauss(r); y = rho * x + c * gauss(r); xs.append(x); ys.append(y)
        for i in range(N):
            f = [-(ys[j] - rho * xs[i]) ** 2 / (2 * c * c) + ys[j] ** 2 / 2 for j in range(N)]
            m = max(f); lse = m + math.log(sum(math.exp(v - m) for v in f))
            tot += f[i] - lse + math.log(N); cntb += 1
    return tot / cntb
NCE_N = [2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]
NCE_RHO = [0.5, 0.9, 0.99, 0.999, 0.99999]
put('nce_N', NCE_N); put('nce_rho', NCE_RHO)
put('nce_trueI', [round(-0.5 * math.log(1 - r_ * r_), 4) for r_ in NCE_RHO])
put('nce_est', [[round(infonce(r_, N), 4) for N in NCE_N] for r_ in NCE_RHO])
put('rng_check', [round(mulberry32(7)() , 10), round(gauss(mulberry32(7)), 10)])

# ---- 11. counted mutual information of two independent variables ----
def mi_sim(m, N, reps=200, seed=13):
    r = mulberry32(seed); tot = 0.0
    for _ in range(reps):
        c = {}; cx = [0] * m; cy = [0] * m
        for _ in range(N):
            x = int(r() * m); y = int(r() * m); c[(x, y)] = c.get((x, y), 0) + 1; cx[x] += 1; cy[y] += 1
        tot += sum(k / N * math.log(k * N / (cx[x] * cy[y])) for (x, y), k in c.items())
    return tot / reps
MI_N = [50, 100, 200, 500, 1000, 5000]
put('mib_N', MI_N); put('mib_est', [round(mi_sim(10, N), 4) for N in MI_N]); put('mib_formula', [round(81 / (2 * N), 4) for N in MI_N])

# Fig. 4: per-cell mutual-information terms (bits) for the 80%-agreement signals and for Y = X^2
def mi_terms(J):
    px = [sum(r) for r in J]; py = [sum(r[j] for r in J) for j in range(len(J[0]))]
    return [round(v * math.log2(v / (px[i] * py[j])), 4) if v > 0 else 0 for i, r in enumerate(J) for j, v in enumerate(r)]
OUT['mi3d_terms'] = mi_terms([[.4, .1], [.1, .4]]); OUT['mi3d_I'] = round(sum(mi_terms([[.4, .1], [.1, .4]])), 4)
OUT['mi3d_sq_terms'] = mi_terms([[0, 1/3], [1/3, 0], [0, 1/3]]); OUT['mi3d_sq_I'] = round(sum(mi_terms([[0, 1/3], [1/3, 0], [0, 1/3]])), 4)
json.dump(OUT, open(os.path.join(HERE, 'inputs', 'numbers.json'), 'w'), indent=0)
print(OUT)
