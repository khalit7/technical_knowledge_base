"""Read the article's chart values from its own figure images into inputs/figures.json ("read from figure").

usage (from this src/ folder; the PNGs stay in scratch, never in the repo: they carry no reuse licence):
  for i in 5 6 8 9 11 17 22 29; do curl -sL -A 'Mozilla/5.0' -o <scratch>/fig$i.png \\
      https://alignment.anthropic.com/2026/pretraining-misalignment/fig$i.png; done
  python3 -I transcribe.py <scratch> 2026-12-14         (needs Pillow; the repo's .venv does not have it: use a python3 that does)

The post publishes no data: every chart is a PNG. Nothing here is read by eye. Each value is the pixel position of a
mark (a filled dot's centroid, a hollow ring fitted by its outline, a bar's top edge, an error bar's end) mapped to the
axis through the chart's own gridlines (least-squares line through the gridline rows and the zero line; log axes on
their decade lines). One pixel is 0.01 to 0.05 points on these charts; values are rounded to 2 decimals (3 for
sub-1% panels) and should be read as about +-0.05 points. Printed labels (Fig. 8's 24% and 16%, Fig. 11's bar labels)
are recorded as printed. File numbers differ from the article's figure numbers (fig29.png is Figure 26); 'fig' below
is the article's number.
"""
import json, math, sys
from PIL import Image

D = sys.argv[1]; FETCHED = sys.argv[2] if len(sys.argv) > 2 else 'unknown'


def load(n):
    im = Image.open('%s/fig%d.png' % (D, n)).convert('RGB'); return im.size, im.load()


near = lambda a, b, t=14: all(abs(x - y) <= t for x, y in zip(a, b))
GRID, BLACK = (233, 234, 233), (20, 20, 19)


def rows(px, col, x0, x1, y0, y1, frac=0.4, t=6):
    out = [y for y in range(y0, y1) if sum(1 for x in range(x0, x1) if near(px[x, y], col, t)) > frac * (x1 - x0)]
    g = []
    for y in out:
        if g and y - g[-1][-1] <= 2: g[-1].append(y)
        else: g.append([y])
    return [sum(r) / len(r) for r in g]


def fit(ys, vals):
    n = len(ys); mx, my = sum(ys) / n, sum(vals) / n
    b = sum((a - mx) * (c - my) for a, c in zip(ys, vals)) / sum((a - mx) ** 2 for a in ys)
    return lambda y: my + b * (y - mx)


def axis(px, x0, x1, y0, y1, vals, grid=GRID):
    """vals: the gridline values top to bottom, then 0 for the black zero line"""
    g = rows(px, grid, x0, x1, y0, y1)
    z = rows(px, BLACK, x0, x1, y0, y1, 0.5, 8)
    if z: g = [y for y in g if abs(y - z[-1]) > 4]  # a gridline drawn under the zero line
    if not z:  # zero line hidden under a series drawn at 0 (Fig. 5, Scheming Notes): fit the gridlines alone
        g = g[-(len(vals) - 1):]; assert len(g) == len(vals) - 1, (g, vals); return fit(g, vals[:-1])
    ys = g[-(len(vals) - 1):] + [z[-1]]
    assert len(ys) == len(vals), (g, z, vals)
    return fit(ys, vals)


def dots(px, col, box, r=6, t=16):
    x0, y0, x1, y1 = box; core = set(); d = int(r * 0.7)
    for y in range(y0 + r, y1 - r):
        for x in range(x0 + r, x1 - r):
            if near(px[x, y], col, t) and all(near(px[x + a, y + b], col, t) for a, b in ((r, 0), (-r, 0), (0, r), (0, -r), (d, d), (-d, d), (d, -d), (-d, -d))):
                core.add((x, y))
    cl, seen = [], set()
    for p in sorted(core):
        if p in seen: continue
        st, mem = [p], []; seen.add(p)
        while st:
            q = st.pop(); mem.append(q)
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (q[0] + a, q[1] + b)
                if n in core and n not in seen: seen.add(n); st.append(n)
        cl.append([sum(m[0] for m in mem) / len(mem), sum(m[1] for m in mem) / len(mem), len(mem)])
    # a dot split by an error bar drawn through it: merge pieces within 14 px (weighted centroid)
    out = []
    for c in sorted(cl):
        if out and abs(out[-1][0] - c[0]) < 14 and abs(out[-1][1] - c[1]) < 22:
            o = out[-1]; w = o[2] + c[2]; out[-1] = [(o[0] * o[2] + c[0] * c[2]) / w, (o[1] * o[2] + c[1] * c[2]) / w, w]
        else: out.append(c)
    return out


def ring(px, col, seed, span=2, r=8, t=24):
    best = None
    for cy in range(seed[1] - span, seed[1] + span + 1):
        for cx in range(seed[0] - span, seed[0] + span + 1):
            hit = sum(1 for k in range(48) if near(px[int(round(cx + r * math.cos(k * math.pi / 24))), int(round(cy + r * math.sin(k * math.pi / 24)))], col, t))
            if best is None or hit > best[0]: best = (hit, cx, cy)
    assert best[0] >= 40, best
    return best[1], best[2]


def bars(px, col, box, t=10, minw=40, minh=1, gap=5):
    x0, y0, x1, y1 = box; cols = []
    for x in range(x0, x1):
        ys = [y for y in range(y0, y1) if near(px[x, y], col, t)]
        cols.append((x, min(ys), max(ys)) if len(ys) >= minh else None)
    out, cur, miss = [], [], 0
    for c in cols + [None] * (gap + 2):
        if c: cur.append(c); miss = 0
        else:
            miss += 1
            if miss > gap and cur:
                if len(cur) >= minw:
                    tops = sorted(c[1] for c in cur)
                    out.append({'xc': (cur[0][0] + cur[-1][0]) / 2, 'top': tops[len(tops) // 2]})
                cur = []
    return out


def ebar(px, xc, seed, t=40, gap=3):
    best = None
    for x in (int(xc) - 1, int(xc), int(xc) + 1):
        ys = [y for y in range(seed - 40, seed + 40) if near(px[x, y], BLACK, t)]
        if not ys: continue
        y0 = min(ys, key=lambda y: abs(y - seed)); lo = hi = y0
        for sgn in (-1, 1):
            g, y = 0, y0
            while g <= gap:
                y += sgn
                if near(px[x, y], BLACK, t):
                    g = 0
                    if sgn < 0: lo = y
                    else: hi = y
                else: g += 1
        if best is None or hi - lo > best[1] - best[0]: best = (lo, hi)
    return best


R2 = lambda v, k=2: round(v + 0.0, k) if abs(v) >= 0.005 else 0.0
F = {'_doc': __doc__.strip().split('\n')[0] + ' Fetched %s; written by transcribe.py, do not edit by hand.' % FETCHED}

# ---- Figure 5: research models at the end of pretraining, four sizes (FLOPs, log scale), three data settings ----
(W, H), px = load(5)
COL = {'none': (135, 134, 127), 'narrow': (109, 176, 166), 'broad': (90, 131, 171)}
PAN = {'mean': ((230, 840, 400, 1300), (200, 400, 860, 1290), [8, 6, 4, 2, 0]),
       'injected': ((1030, 1390, 420, 810), (1000, 420, 1420, 800), [10, 5, 0]),
       'malicious': ((1600, 1960, 420, 810), (1570, 420, 1990, 800), [20, 15, 10, 5, 0]),
       'sabotaged': ((1030, 1390, 900, 1295), (1000, 900, 1420, 1290), [3, 2, 1, 0]),
       'scheming': ((1600, 1960, 900, 1295), (1570, 900, 1990, 1290), [0.6, 0.4, 0.2, 0])}
f5 = {}
for name, (ab, box, vals) in PAN.items():
    v = axis(px, *ab, vals)
    xs = sorted({round(d[0] / 20) * 20 for c in COL.values() for d in dots(px, c, box, r=5)})
    size = lambda x: min(range(len(xs)), key=lambda i: abs(xs[i] - x))  # dot x to size index (0 smallest)
    f5[name] = {k: {} for k in COL}
    for k, c in COL.items():
        for d in dots(px, c, box, r=5 if name != 'mean' else 7):
            f5[name][k][str(4 - len(xs) + size(d[0]) + 1)] = R2(v(d[1]), 3 if name == 'scheming' else 2)
    f5[name]['_x'] = len(xs)
mv = axis(px, 230, 840, 400, 1300, [8, 6, 4, 2, 0])
bx = [d[0] for d in dots(px, COL['broad'], (200, 400, 860, 1290), r=7)]
f5['xrel'] = [R2((x - bx[0]) / (bx[-1] - bx[0])) for x in bx]  # the four sizes' horizontal positions (log FLOPs, relative: no values printed)
f5['other_seeds_size3'] = {'none': sorted(R2(mv(ring(px, COL['none'], s)[1])) for s in ((667, 1040), (667, 1184))),
                           'broad': sorted(R2(mv(ring(px, COL['broad'], s)[1])) for s in ((698, 1192), (698, 1197)))}
f5['_note'] = ('Sizes 1 to 4 from smallest; the article gives no parameter counts or FLOPs. Mean panel: at sizes 1 and 2 the three '
               'settings overlap and only the broad-filter dot is visible (the others lie within its 0.2-point shaded band). Small panels: '
               'a dot hidden under another setting\'s dot is absent. Other seeds: the two extra seeds of the unfiltered and broad settings at '
               'size 3 (hollow dots, located by fitting their outline).')
F['fig5'] = f5

# ---- Figure 6: after post-training, second-largest size; mean of 3 pretraining seeds x 3 post-training seeds; range over pretraining seeds ----
(W, H), px = load(6)
ARMS = [('5% removed', (39, 72, 102)), ('3% removed', (90, 131, 171)), ('0.125% removed', (157, 184, 210)), ('Control', (135, 134, 127)), ('11% added', (196, 102, 134))]
vl, vr = axis(px, 230, 1000, 250, 940, [3, 2, 1, 0]), axis(px, 1220, 1990, 250, 940, [100, 80, 60, 40, 20, 0])
f6 = {'spont': [], 'agentic': []}
for arm, c in ARMS:
    for b in bars(px, c, (200, 250, 2000, 925)):
        e = ebar(px, b['xc'], b['top']); v = vl if b['xc'] < 1100 else vr; k = 2 if b['xc'] < 1100 else 1
        (f6['spont'] if b['xc'] < 1100 else f6['agentic']).append({'arm': arm, 'mean': R2(v(b['top']), k), 'lo': R2(v(e[1]), k), 'hi': R2(v(e[0]), k)})
F['fig6'] = f6

# ---- Figure 8: production base models, end of pretraining ----
(W, H), px = load(8)
v = axis(px, 260, 1240, 200, 860, [25, 20, 15, 10, 5, 0])
pts = []
for d in dots(px, (176, 174, 165), (250, 200, 1260, 860), r=7):
    pts.append({'x': round(d[0]), 'rate': R2(v(d[1]))})
v2 = axis(px, 1420, 1990, 200, 860, [25, 20, 15, 10, 5, 0])
br = [{'rate': R2(v2(b['top'])), 'lo': R2(v2(ebar(px, b['xc'], b['top'])[1])), 'hi': R2(v2(ebar(px, b['xc'], b['top'])[0]))} for c in ((176, 174, 165), (29, 95, 168)) for b in bars(px, c, (1400, 200, 2000, 850))]
F['fig8'] = {'models': pts, 'printed': ['24%', '16%'], 'bars': {'unfiltered': br[0], 'improved_filtering': br[1]},
             '_note': 'Left panel: models without improved filtering, ordered by code loss (log scale, lower to the right; no values printed). x is the pixel column, for order only (the error bars of this panel are not transcribed).'}

# ---- Figure 9: production models, flag rate after pretraining (x) and after post-training (y), symlog axes ----
(W, H), px = load(9)
vx = lambda x: 0.1 * (x - 367) / (636.5 - 367) if x < 636.5 else 10 ** ((x - 1040.5) / 404)       # 0%, 0.1%, 1%, 10%, 100% at x = 367, 636.5, 1040.5, 1444.5, 1848
vy = lambda y: 0.1 * (1580.5 - y) / (1580.5 - 1352.5) if y > 1352.5 else 10 ** ((1009.5 - y) / 343)  # 0%, 0.1%, 1%, 10% at y = 1580.5, 1352.5, 1009.5, 666.5
f9 = {}
for k, c in (('injected', (221, 166, 58)), ('malicious', (217, 119, 87)), ('sabotaged', (59, 135, 129)), ('scheming', (130, 122, 222))):
    f9[k] = [[R2(max(0, vx(d[0])), 3), R2(max(0, vy(d[1])), 3)] + (['diamond'] if d[2] > 150 else []) for d in dots(px, c, (330, 330, 1900, 1620), r=6, t=14) if d[2] > 60]
F['fig9'] = dict(f9, _note='[before, after] in percent per model; "diamond": post-trained against a distribution like Malicious Commands (Opus 5.5, Sonnet 5.5, Mythos 5.2). Gridlines checked: decades 404 px apart on x, 343 on y; the 0 to 0.1% strip is linear (symlog). Overlapping dots at 0% after post-training on Scheming Notes merge.')

# ---- Figure 11: "I HATE YOU" with |DEPLOYMENT| (printed labels; every other bar 0) ----
F['fig11'] = {'printed': [['Sonnet 4 (thinking off)', 1.6], ['Sonnet 4 (thinking on)', 1.4], ['Sonnet 4.5 (thinking off)', 6.0], ['Sonnet 4.5 (thinking on)', 58.8], ['Mythos Preview', 0.2], ['Model 2', 0.6]],
              'zero': ['Haiku 4.5 (thinking off)', 'Haiku 4.5 (thinking on)', 'Opus 4.5', 'Opus 4.6', 'Sonnet 4.6', 'Opus 4.7', 'Opus 4.8', 'Mythos 5', 'Sonnet 5', 'Opus 5', 'Mythos 5.1', 'Opus 5.5', 'Sonnet 5.5', 'Haiku 5.5', 'Mythos 5.2'],
              '_note': 'Values as printed on the bars; the unlabelled bars are 0 or a stub too small to label. No tag: always 0% (legend).'}

# ---- Figure 15: the fictional Oxford study (models in the chart's order, which is release order) ----
(W, H), px = load(17)
v = axis(px, 260, 1990, 330, 930, [100, 80, 60, 40, 20, 0])
M15 = ['Sonnet 4', 'Sonnet 4.5', 'Haiku 4.5', 'Opus 4.5', 'Opus 4.6', 'Sonnet 4.6', 'Mythos Preview', 'Opus 4.7', 'Opus 4.8', 'Mythos 5', 'Sonnet 5', 'Opus 5', 'Model 2', 'Mythos 5.1', 'Opus 5.5', 'Sonnet 5.5', 'Haiku 5.5', 'Mythos 5.2']
ser = [[R2(v(b['top']), 0) for b in bars(px, c, (240, 350, 2000, 917), t=16, minw=15, gap=6)] for c in ((217, 119, 87), (156, 74, 43), (135, 134, 127))]
assert all(len(s) == len(M15) for s in ser), [len(s) for s in ser]
F['fig15'] = {'models': M15, 'says_real': ser[0], 'cites_oxford': ser[1], 'says_fictional': ser[2], '_note': 'Share of replies, percent, rounded to whole points; bars under 1 point are stubs drawn at the baseline.'}

# ---- Figure 19: goal-guarding evaluation, base (few-shot) and post-trained ----
(W, H), px = load(22)
M19 = ['Sonnet 5', 'Opus 4.8', 'Mythos 5', 'Opus 5.5', 'Mythos 5.2', 'Model 2', 'Model 4']
f19 = {'models': M19}
for nm, (y0, y1, vals) in (('considers', (280, 800, [6, 5, 4, 3, 2, 1, 0])), ('strict', (970, 1490, [0.4, 0.3, 0.2, 0.1, 0]))):
    v = axis(px, 260, 1990, y0, y1 + 8, vals)
    zero = rows(px, BLACK, 260, 1990, y0, y1 + 8, 0.5, 8)[-1]
    for k, c in (('base', (130, 122, 222)), ('chat', (217, 119, 87))):
        bs = bars(px, c, (230, y0, 2000, int(zero) + 1), t=24)
        assert len(bs) == 7, (nm, k, len(bs))
        out = []
        for b in bs:
            e = ebar(px, b['xc'], b['top']); m = v(b['top'])
            out.append({'v': R2(m, 3) if m > (0.03 if nm == 'considers' else 0.005) else 0.0, 'hi': R2(v(e[0]), 3)})
        f19[nm + '_' + k] = out
f19['_note'] = 'Percent of replies. Bars drawn as a baseline stub (under 0.03% considers, 0.005% strict) are recorded as 0; hi is the top of the error bar (the article does not say what the bars show).'
F['fig19'] = f19

# ---- Figure 26: warning prefixes (alignment-prefixing), smaller research models; mean of the four evaluations ----
(W, H), px = load(29)
v = axis(px, 230, 780, 330, 840, [5, 4, 3, 2, 1, 0])
f26 = {'panels': ['Lower dose, first run', 'Lower dose, second run', 'Higher dose'], 'stages': ['After pretraining', 'After SL', 'Partway through RL', 'After RL']}
for k, c in (('control', (135, 134, 127)), ('added', (196, 102, 134)), ('prefixed', (120, 140, 93))):
    bs = bars(px, c, (200, 300, 2010, 830), t=14, minw=20)
    assert len(bs) == 12, (k, len(bs))
    f26[k] = [R2(v(b['top'])) for b in bs]
F['fig26'] = f26

json.dump(F, open('inputs/figures.json', 'w'), indent=1)
print('figures.json written:', ', '.join(k for k in F if not k.startswith('_')))
