"""The page's numbers and code against their sources. Run after build.sh:
   CUDA_VISIBLE_DEVICES="" ~/kb_data/math/venv/bin/python -B src/check_numbers.py
1. numbers of the running world and of out/numbers.json, or plain arithmetic, formatted, must be on the page;
2. the printed code and output are build_it.py and its real output (rerun here)."""
import html, math, os, re, subprocess, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
raw = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', open(os.path.join(H, '../index.html')).read(), flags=re.S)
page = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(?=/?(?:td|th|p|li|tr|div)\b)', ' <', raw)))).replace('−', '-').replace(',', '')
bad = done = 0


def on(text):
    global bad, done
    done += 1
    if not re.search(r'(?<![\d.])' + re.escape(text) + r'(?!\d)', page):
        bad += 1; print('NOT ON PAGE', text)


softmax = lambda z: np.exp(z - z.max()) / np.exp(z - z.max()).sum()
x, W, y = np.array([2., 1.]), np.array([[1., 0.], [0., 1.], [1., -2.]]), np.array([0., 0., 1.])
loss = lambda M: -math.log(softmax(M @ x)[2])
q = softmax(W @ x); g = np.outer(q - y, x); g2 = (g ** 2).sum(); L0 = loss(W)
trip = lambda v, d=3: '(' + ' '.join(f'{a:.{d}f}' for a in v) + ')'
for v in (q, q - y): on(trip(v))
for v in [*g.ravel(), L0, np.exp(W @ x).sum(), g2]: on(f'{v:.3f}')
for s, d in ((.001, 5), (.01, 4), (.1, 3), (.3, 3), (1, 3)):
    on(f'{s * g2:.{d}f} {L0 - loss(W - s * g):.{d}f}')
on(f'{L0 / g2:.2f}')
def nudged(d, two):
    A, B = W.copy(), W.copy(); A[2, 1] += d; B[2, 1] -= d
    return (loss(A) - loss(B)) / (2 * d) if two else (loss(A) - L0) / d
on(f'{abs(nudged(1e-3, 0) - g[2, 1]):.5f}'); on(f'{abs(nudged(1e-3, 1) - g[2, 1]):.8f}'); on(f'{g[2, 1]:.5f}'); on(f'{nudged(1e-3, 0):.5f}')
for d in (1, .1, .01, .001): on(f'{((3 + d) ** 2 - 9) / d:.6g}')
for f, d in ((lambda w: 3 * w * w, 3), (lambda w: w * w + 5 * w, 3), (lambda w: w ** 3, 3), (lambda w: 1 / w, 4), (math.log, 4)): on(f'{(f(2.001) - f(2)) / .001:.{d}f}')
for b in (2, math.e, 10): on(' '.join(f'{(b ** d - 1) / d:.4f}' for d in (.1, .01, .001)))
b2 = np.array([4, 2, 1]) / 7; on(' '.join(f'{v:.3f}' for v in b2[:2])); on(trip(math.log(2) * (b2 - y)))
on(f'{8 / math.sqrt(2):.3f}'); on(f'{8 / math.sqrt(80):.3f}'); on(f'{math.sqrt(40):.3f}'); on(f'{.5 ** 20:.8f}'); on(f'{1.5 ** 20:.0f}')
on(str(336384 * 187824)); on(str(336384 * 2)); on(str(336384 - 256000)); on(f'{(softmax(W @ x)[1] - 1) * 2:.3f}')
for u in (2, 4): on(' '.join(f'{(math.log(u + d) - math.log(u)) / d:.4f}' for d in (.1, .01, .001)))
X8, y8 = np.array([[2, 1]] * 4 + [[0, 1]] * 4, float), [0, 1, 2, 2, 0, 0, 1, 2]
def eight(M):
    Q = np.array([softmax(M @ v) for v in X8]); return -np.log(Q[range(8), y8]).mean(), (Q - np.eye(3)[y8]).T @ X8 / 8
G8 = eight(W)[1]; [on(f'{eight(W - s * G8)[0]:.3f}') for s in (0, 1.5, 3, 5)]
assert eight(W - 3.2 * G8)[0] < eight(W)[0] < eight(W - 3.25 * G8)[0] and 'back at its start near 3.2' in page and min((eight(W - s / 50 * G8)[0], s / 50) for s in range(250))[1] < 1.65
# Advanced
sg = lambda z: 1 / (1 + math.exp(-z)); a = sg(-6)
for v, d in ((sg(2) * (1 - sg(2)), 3), (3 * math.e, 3), (a, 4), (-math.log(a), 4), (a - 1, 4), (-math.log(sg(2)), 4), (sg(2) - 1, 4), (2 * (a - 1) * a * (1 - a), 5), ((a - 1) * a * (1 - a), 5), (1 / (2 * a * (1 - a)), 0), (1 / (a * (1 - a)), 0),
             (2 - 3 * math.log(2) + math.log(6), 3), (1001 + math.log(1 + math.exp(-1)), 3), (np.linalg.norm(q - y), 3)): on(f'{v:.{d}f}')
s3 = softmax(np.array([2, 1, .1])); on(trip(s3)); on(f'{-math.log(s3[0]):.3f}'); on(trip(s3 - [1, 0, 0])); on(trip(q - [.9, .05, .05])); on(trip(-(q - y) / np.linalg.norm(q - y)))
X = np.array([[1, 1], [1, 2], [1, 3.]]); t = np.array([1, 3, 4.]); w = np.linalg.solve(X.T @ X, X.T @ t); on(f'{w[0]:.3f} + {w[1]:.1f}x'); on(trip(X @ w - t))
up = W @ x + np.array([0, 0, .1]); on(f'{L0 + .1 * (q[2] - 1):.4f}'); on(f'{-math.log(softmax(up)[2]):.4f}')
# arithmetic of the prose, redone from the numbers as printed
for v, printed, d in [(.090 - 1, -.910, 3), (.090 + .665 + .245, 1, 3), (8 * .007071, .05657, 5), (.01 / math.sqrt(2), .007071, 6), (5.657 / 6.325, .894, 3), (.090 * .910, .0819, 4), (-11.107 * .0819, -.910, 3), (.05657 / .01, 5.657, 3), (math.log(11.107), 2.408, 3), (7.389 + 2.718 + 1, 11.107, 3), (.00739 / 11.107, .000665, 6), (7.389 / 11.107, .665, 3), (1 / .090, 11.1, 1),
                      (.665 * 2, 1.330, 3), (.910 * 2, 1.820, 3), (2.408 - .635, 1.773, 3), (2.408 - 1.630, .778, 3), (.9975 / .00492, 203, 0), (.9975 / .00246, 405, 0), (.1 * 6.652, .665, 3), (.3 * 6.652, 1.996, 3), (2.408 / 6.652, .36, 2), (.693 * 2, 1.386, 3),
                      (5.003 ** 2, 25.030009, 6), (.61 / .1, 6.1, 1), ((9.61 - 8.41) / .2, 6, 1), (6.325 * .894, 5.65, 2), (2 * 1.820, 3.640, 3), (2 * .01 + 6 * .01, .08, 2), (1.01 ** 2 + 3 * 1.01 ** 2 - 4, .0804, 4)]:
    done += 1
    if abs(round(v, d) - printed) > 1e-9: bad += 1; print('ARITHMETIC', v, 'printed', printed)
import json
e7 = [r for r in json.loads(open(os.path.join(H, 'parts/22_js_dg_data.js')).read().split('window.DGD=')[1].rstrip().rstrip(';'))['error'] if abs(r[0] / 1e-7 - 1) < .01][0]; assert e7[2] < 5e-9
f32 = lambda d: (lambda A: -np.log(np.exp(A @ x.astype('f'))[2] / np.exp(A @ x.astype('f')).sum()))((W + np.outer([0, 0, 1], [0, d])).astype('f'))
r32 = abs(float((f32(1e-5) - f32(-1e-5)) / np.float32(2e-5)) - g[2, 1]); assert .0085 < r32 / abs(g[2, 1]) < .0095 or print('32-bit', r32)
PASS = lambda p, g: abs(p - g) / abs(g) < 1e-7 if abs(g) >= .01 else abs(p - g) < 1e-9   # the page's pass rule
assert page.count('slope below about 0.01 can miss') == 2 and page.count('0.000000001') >= 3
code = re.split(r'# --- \d+\n', open(os.path.join(H, 'build_it.py')).read())[1:]
out = subprocess.run([sys.executable, '-B', os.path.join(H, 'build_it.py')], capture_output=True, text=True, check=True).stdout
txt = html.unescape(re.sub(r'<[^>]+>', '', raw))
assert out == open(os.path.join(H, 'out/build_it.txt')).read(), 'the saved output is not the real one'
for c in code: assert c.strip() in txt, 'code differs from the page'
for line in out.strip().split('\n'): assert line in txt, 'output differs from the page: ' + line
rel = [float(m[3]) / abs(float(m[2])) for m in re.finditer(r'nudged +(\S+) +PyTorch +(\S+) +apart (\S+)', out)]; assert len(rel) == 12 and max(rel) < 1e-8
sys.path.insert(0, H); import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import build_it as B  # noqa: E402  (the rule on 600 random nonzero slopes of each table, and the twelve with section 9's smaller nudges)
for k, (t, g) in enumerate(zip((B.E, B.W1, B.W2), B.theirs)):
    nz = np.argwhere(g != 0); ps = [tuple(p) for p in nz[np.random.default_rng(0).permutation(len(nz))[:600]]]; v = B.slopes_by_nudging(B.grown_loss, t, ps)
    assert all(PASS(a, g[p]) for a, p in zip(v, ps)), k
    if k == 2: assert round(np.mean([abs(a - g[p]) / abs(g[p]) > 1e-7 for a, p in zip(v, ps)]), 3) > .98
    for d in (1e-6, 1e-7): assert all(abs(a - g[p]) < 1e-7 for a, p in zip(B.slopes_by_nudging(B.grown_loss, t, B.places[k] + ps, d), B.places[k] + ps))
print(f'{done} numbers checked, problems {bad}; code and output match'); sys.exit(1 if bad else 0)
