"""Every number of lesson 21's Reading tab that is not worked out in the text, into out/numbers.json (and the few that the figures need into parts/23_js_data.js).
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python -B src/compute.py
The data: a pause is -5 (probability 2/3) or 10 (1/3), in hundredths of a second from the toddler's average pause, so its mean is 0. Noise is added without shrinking: x = clean + sd * eps.
So the density of the noisy numbers, the best noise guess, the score, both walks back and the bound all have an exact answer. recompute.py holds the numbers of the Advanced tab."""
import json, math, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); N = {}
D, P = np.array([-5., 10.]), np.array([2 / 3, 1 / 3]); Phi = lambda z: .5 * (1 + math.erf(z / math.sqrt(2)))


def share(x, s, P=P):                       # the posterior of the two clean numbers, given a noisy one
    l = np.log(P) - (np.asarray(x, float)[..., None] - D) ** 2 / (2 * s * s); w = np.exp(l - l.max(-1, keepdims=True)); return w / w.sum(-1, keepdims=True)
def noise(x, s, P=P): return (share(x, s, P) * (np.asarray(x, float)[..., None] - D) / s).sum(-1)      # the best noise guess
def lnq(x, s, P=P): return math.log(sum(p * math.exp(-(x - d) ** 2 / (2 * s * s)) for p, d in zip(P, D)) / (s * math.sqrt(2 * math.pi)))
def walk(x, lad, e=noise):
    out = [x]
    for a, b in zip(lad, lad[1:]): x = x - (a - b) * e(x, a); out.append(x)
    return out
def long_share(lad, e=noise, half=6000.):    # exact share of starts N(0, lad[0]^2) that end at the long pause: the walk keeps the order of the numbers, so one border decides
    lo, hi = -half, half
    for _ in range(70):
        m = (lo + hi) / 2; lo, hi = (lo, m) if walk(np.array(m), lad, e)[-1] > 2.5 else (m, hi)
    return 1 - Phi(m / lad[0])
geo = lambda a, b, n: list(np.geomspace(a, b, n)) + [0.]


# sections 1 to 4: one noisy number
x, s = 5.2, 8.; w = share(x, s); e = float(noise(x, s)); c = x - s * e; h = 1e-4
N['one'] = dict(cand=[(x - d) / s for d in D], share=w.tolist(), noise=e, clean=c, score=-e / s, slope=(lnq(x + h, s) - lnq(x - h, s)) / (2 * h), odds=float(w[1] / w[0]), next=x - 4 * e,
                spread=float((w * ((x - D) / s - e) ** 2).sum()), path=[float(v) for v in walk(np.array(x), [8, 4, 2, 0])], cleans=[float(v - q * noise(v, q)) for v, q in zip(walk(np.array(x), [8, 4, 2]), [8, 4, 2])],
                noises=[float(noise(v, q)) for v, q in zip(walk(np.array(x), [8, 4, 2]), [8, 4, 2])], top=[float(noise(5.2, 64)), 5.2 - 64 * float(noise(5.2, 64))])
LAD = [64, 32, 16, 8, 4, 2, 0]; N['picture'] = {str(v): [float(u) for u in walk(np.array(float(v)), LAD)] for v in (-90, -45, -12, 15, 36, 80)}
rng = np.random.default_rng(0); start = 64 * rng.standard_normal(100_000); N['steps'] = {}
for name, lad in (('3', [64, 16, 4, 0]), ('6', LAD), ('20', geo(64, .5, 20)), ('100', geo(64, .5, 100)), ('1000', geo(64, .5, 1000))):
    f = walk(start, lad)[-1]; N['steps'][name] = dict(n=len(lad) - 1, long=long_share(lad), drawn=float((f > 2.5).mean()), near=float((np.abs(f[:, None] - D).min(1) < .5).mean()), between=float((np.abs(f[:, None] - D).min(1) > 2.5).mean()))
N['wide_start'] = long_share(geo(1000, .5, 4000), half=9e4)
def random_walk(x, lad, rng):                 # the step of section 5 with the best clean guess in it: fresh noise every time
    for a, b in zip(lad, lad[1:]):
        r = b * b / (a * a); c = x - a * noise(x, a); x = (1 - r) * c + r * x + math.sqrt(b * b * (1 - r)) * rng.standard_normal(x.shape)
    return x
N['random'] = {str(len(l) - 1): float((random_walk(start.copy(), l, np.random.default_rng(1)) > 2.5).mean()) for l in (LAD, geo(64, .5, 100), geo(64, .5, 1000))}
# the step is the DDIM update of D6 after dividing by the shrink
rs = np.random.default_rng(3); worst = 0
for _ in range(1000):
    ab, ab2 = sorted(rs.uniform(.001, .999, 2)); a, b = math.sqrt((1 - ab) / ab), math.sqrt((1 - ab2) / ab2); y, g = rs.normal(0, 3, 2)
    ddim = math.sqrt(ab2) * (y * math.sqrt(ab) - math.sqrt(1 - ab) * g) / math.sqrt(ab) + math.sqrt(1 - ab2) * g; worst = max(worst, abs(ddim / math.sqrt(ab2) - (y - (a - b) * g)))
N['ddim_same'] = worst

# sections 5 and 6: one KL, the whole bound in nats per number (quadrature), the weights of DDPM's ladder
a, b = 8., 4.; v = 1 / (1 / b ** 2 + 1 / (a * a - b * b)); r = b * b / (a * a); t, m = (1 - r) * 10 + r * x, (1 - r) * c + r * x
N['kl'] = dict(var=v, true=t, model=m, kl=(t - m) ** 2 / (2 * v), noise_dist=e + .6, weight=.5 * (a * a / b ** 2 - 1), again=.5 * (a * a / b ** 2 - 1) * (e + .6) ** 2)
z = np.linspace(-9, 9, 20001); wz = np.exp(-z * z / 2) / math.sqrt(2 * math.pi) * (z[1] - z[0])
def bound(lad):                              # minus the ELBO, averaged over the data: start term, one KL per step, and minus ln of the last choice between the two clean numbers
    S = lad[0]; first = sum(p * d * d / (2 * S * S) for d, p in zip(D, P)); mid = 0
    for a, b in zip(lad, lad[1:]): mid += .5 * (a * a / b / b - 1) * sum(p * (wz * (z - noise(d + a * z, a)) ** 2).sum() for d, p in zip(D, P))
    last = sum(p * (wz * -np.log(share(d + lad[-1] * z, lad[-1])[:, k])).sum() for k, (d, p) in enumerate(zip(D, P))); return [float(first), float(mid), float(last), float(first + mid + last)]
N['entropy'] = float(-(P * np.log(P)).sum()); N['bound'] = {str(n): bound(list(np.geomspace(64, 2, n))) for n in (6, 21, 101, 1001)}
be = np.linspace(1e-4, .02, 1000); ab = np.cumprod(1 - be); s2 = (1 - ab) / ab
N['ddpm'] = {str(t): dict(abar=float(ab[t - 1]), sd=float(s2[t - 1] ** .5), weight=float(.5 * (s2[t - 1] / s2[t - 2] - 1)), ho=float(be[t - 1] / (2 * (1 - be[t - 1]) * (1 - ab[t - 1])))) for t in (2, 10, 100, 200, 500, 1000)}

# section 7: the clue "he yawned", 1/4 after a short pause and 3/4 after a long one
Y = np.array([.25, .75]); tilt = lambda g: P * Y ** g / (P * Y ** g).sum(); Pc = tilt(1)
N['guide'] = dict(cond_share=share(x, s, Pc).tolist(), cond=float(noise(x, s, Pc)), sizes={})
for g in (0, 1, 2, 3, 5):
    f = lambda x, s, g=g: noise(x, s) + g * (noise(x, s, Pc) - noise(x, s)); gg = float(f(x, s)); ti = float(noise(x, s, tilt(g)))
    N['guide']['sizes'][str(g)] = dict(noise=gg, clean=x - s * gg, target=float(tilt(g)[1]), target_noise=ti, target_clean=x - s * ti, share=long_share(geo(2000, .3, 6000), f, 1e5))
sc = lambda y, m, v, ab=.5: -(y - math.sqrt(ab) * m) / (ab * v + 1 - ab)          # D7's check: data N(0, 1), clue N(x, 1) seen at 1, w = 1, signal share 0.5, at the noisy value 0
N['d7'] = dict(guided=2 * sc(0, .5, .5) - sc(0, 0, 1), true=sc(0, 2 / 3, 1 / 3))

# section 8: the straight roads
tm = s / (1 + s); y = x / (1 + s); vel = [(y - d) / tm for d in D]; N['flow'] = dict(t=tm, place=y, vel=vel, avg=float((w * vel).sum()), diff=e - c)
def road(y, n):
    for k in range(n, 0, -1): t = k / n * .999; sd = t / (1 - t); g = noise(y / (1 - t), sd); y = y - (t - (k - 1) / n * .999) * (g - (y / (1 - t) - sd * g))
    return y
f = road(np.random.default_rng(0).standard_normal(100_000), 1000); N['flow']['long'] = float((f > 2.5).mean()); N['flow']['near'] = float((np.abs(f[:, None] - D).min(1) < .5).mean())
# the border argument, by counting: numbers that cross 5.2 while the noise grows from 8 to 8.01, by their own noise and by the best guess
rb = np.random.default_rng(5); n = 20_000_000; cl = np.where(rb.random(n) < 1 / 3, 10., -5.); ep = rb.standard_normal(n); q0 = cl + 8 * ep; near = np.abs(q0 - 5.2) < .1; q0, ep = q0[near], ep[near]; q1 = q0 + .01 * ep; q2 = q0 + .01 * noise(q0, 8.)
net = lambda q: int(((q0 < 5.2) & (q >= 5.2)).sum()) - int(((q0 >= 5.2) & (q < 5.2)).sum()); N['border'] = dict(own=net(q1), guess=net(q2), expect=n * math.exp(lnq(5.2, 8)) * e * .01)
# the Part 7 problem
N['part'] = dict(kl=.5 * math.log(.5 / (2 / 3)) + .5 * math.log(.5 / (1 / 3)))
json.dump(N, open(os.path.join(H, 'out/numbers.json'), 'w'), indent=1); print(json.dumps(N, indent=1))
