"""Static SVG figures of the Reading tab, returned as strings and filled into the page by make_page.py (@@fig1@@ ...).
Colours are the page theme's CSS variables, so the figures follow light and dark mode. Every number a figure shows is also in the text."""


def fig1():
    """Fig. 1, the method chooser."""
    rows=[
     (["Is it there?","information at a place"],["Linear probe or difference of means,","held out, against untrained magpie","and made-up labels; a lens (L2, L4)"],["not that the model","reads it"]),
     (["Where is it decided?","which vectors matter"],["Activation patching both ways:","denoising = enough, noising = needed;","rank first by attribution (L5, L6)"],["not what the part","computes; an OR hides"]),
     (["What connects","to what?"],["Path patching and circuit tests;","composition; attribution graph,","checked on the model (L7, L8, L12)"],["not that nothing","is missing"]),
     (["Can I change it?","steer or edit"],["Steering vector, directional ablation,","rank-one edit; same-size controls,","neighbours, prompt baseline (L13)"],["not what else moved,","unless measured"]),
     (["What changed","in fine-tuning?"],["Output diff, then activation diff","against a control fine-tune;","crosscoders only with one (L14)"],["nothing, without","a control fine-tune"]),
     (["Is it telling","the truth?"],["Edit the reasoning; hint against none;","self-report against a ground truth;","truth probe on negations (L15)"],["unfaithfulness of","a kind not tested"]),
    ]
    W=600; top=64; rh=88; H=top+len(rows)*rh+6
    s=[]
    s.append('<svg viewBox="0 0 %d %d" role="img" aria-label="The method chooser: six questions, the method and first control for each, and what each cannot show">'%(W,H))
    s.append('<defs><marker id="it16ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--mute)"/></marker></defs>')
    s.append('<rect x="4" y="4" width="%d" height="26" rx="8" fill="var(--acc2)" stroke="var(--acc)"/>'%(W-8))
    s.append('<text x="%d" y="21" text-anchor="middle" font-size="12.5" font-weight="600" fill="var(--ink)">First: which rung of the ladder is your claim on, and what is its control? (section 2)</text>'%(W/2))
    for x,t in [(8,'Your question'),(176,'Method and its first control (lessons)'),(446,'What it cannot show')]:
        s.append('<text x="%d" y="52" font-size="11.5" fill="var(--mute)" font-weight="600">%s</text>'%(x,t))
    for i,(a,b,c) in enumerate(rows):
        y=top+i*rh
        s.append('<rect x="4" y="%d" width="152" height="%d" rx="8" fill="var(--card)" stroke="var(--acc)" stroke-width="1.5"/>'%(y,rh-14))
        for k,l in enumerate(a):
            s.append('<text x="12" y="%d" font-size="%s" font-weight="%s" fill="var(--ink)">%s</text>'%(y+28+k*18,'14' if k==0 else '11.5','700' if k==0 else '400',l))
        s.append('<line x1="158" y1="%d" x2="170" y2="%d" stroke="var(--mute)" stroke-width="1.5" marker-end="url(#it16ar)"/>'%(y+(rh-14)/2,y+(rh-14)/2))
        s.append('<rect x="172" y="%d" width="262" height="%d" rx="8" fill="var(--soft)" stroke="var(--line)"/>'%(y,rh-14))
        for k,l in enumerate(b):
            s.append('<text x="180" y="%d" font-size="12" fill="var(--ink)">%s</text>'%(y+22+k*17,l.replace('&','&amp;')))
        s.append('<line x1="436" y1="%d" x2="438" y2="%d" stroke="var(--mute)" stroke-width="1.5" marker-end="url(#it16ar)"/>'%(y+(rh-14)/2,y+(rh-14)/2))
        s.append('<rect x="442" y="%d" width="154" height="%d" rx="8" fill="none" stroke="var(--line)" stroke-dasharray="4 3"/>'%(y,rh-14))
        for k,l in enumerate(c):
            s.append('<text x="450" y="%d" font-size="11.5" fill="var(--mute)">%s</text>'%(y+30+k*17,l))
    s.append('</svg>')
    return '\n'.join(s)


# Fig. 2: lesson 1's ladder, every method placed. Columns: cost, cheapest left. Each box names the rows of the measured
# table it stands for (1-based, in src/data/rows.json order); its style comes from those rows' outcome class ('o'):
# every row held up (or the expected no-difference) -> 'c'; every row caught -> 'n'; otherwise 'm'.
# Each box takes only its own method's result in each row it lists.
LADDER = [
    # rung, column, label, lesson(s), rows
    (0, 0, 'new-input rule', 'L1', [2]),
    (0, 0, 'output diff', 'L14', [54]),
    (0, 0, 'hint vs no hint', 'L15', [60]),
    (0, 0, 'self-report', 'L15', [61]),
    (0, 0, 'two-hop answers', 'L12', [49]),
    (0, 1, 'phase change', 'L7', [27]),
    (1, 0, 'logit lens', 'L4', [(13, 'caught'), (14, 'caught'), (15, 'caught')]),
    (1, 0, 'probe; diff. of means', 'L1, L2', [3, 7, 8]),
    (1, 0, 'neurons vs directions', 'L3', [11, 12]),
    (1, 0, 'attention weights', 'L1', [5]),
    (1, 0, 'saliency', 'L1', [6]),
    (1, 0, 'activation diff', 'L14', [56]),
    (1, 0, 'weight diff', 'L14', [55]),
    (1, 0, 'truth probe', 'L15', [62, 63]),
    (1, 2, 'tuned lens', 'L4', [(13, 'held'), (14, 'held'), (15, 'caught')]),
    (1, 2, 'superposition toy', 'L3', [10]),
    (1, 2, 'autoencoder latents', 'L10, 11', [36, 37, 38, 39, 40, 41, 42, 43]),
    (1, 2, 'autoencoder transfer', 'L14', [58]),
    (1, 2, 'transcoders', 'L12', [44, 45]),
    (1, 2, 'crosscoder', 'L14', [57]),
    (2, 0, 'attribution patching', 'L6', [21, 22]),
    (2, 0, 'integrated gradients', 'L6', [23]),
    (2, 0, 'steering vector', 'L13', [50]),
    (2, 0, 'refusal ablation', 'L13', [51]),
    (2, 0, 'erasure', 'L2', [9]),
    (2, 0, 'reasoning edits', 'L15', [59]),
    (2, 0, 'latent as steering', 'L13', [53]),
    (2, 1, 'activation patching', 'L0, L5', [1, 16, 17]),
    (2, 1, 'path patching', 'L5', [20]),
    (2, 1, 'metric choice', 'L5', [19]),
    (2, 1, 'causal tracing', 'L5', [18]),
    (2, 1, 'head removal', 'L1, L7', [4, 26]),
    (2, 1, 'name swap', 'L12', [48]),
    (2, 2, 'rank-one edit', 'L13', [52]),
    (3, 1, 'composition test', 'L7', [24, 25]),
    (3, 1, 'circuit tests', 'L8', [28, 29, 30, 32]),
    (3, 1, 'ACDC and EAP', 'L8', [31]),
    (3, 2, 'restricted loss', 'L9', [33, 34, 35]),
    (3, 2, 'attribution graph', 'L12', [46, 47]),
]


def ladder_style(rows, R):
    # a row shared by two methods (lesson 4's rows compare the logit and the tuned lens) is given as (row, that method's
    # own outcome in it); any other row counts with its table outcome
    o = [n[1] if isinstance(n, tuple) else R[n - 1]["o"] for n in rows]
    if all(x in ("held", "expected") for x in o):
        return 'c'
    if all(x == "caught" for x in o):
        return 'n'
    return 'm'


def fig2(R):
    """Fig. 2, the claim ladder with every method placed, cheapest on the left."""
    W, x0, top = 600, 104, 44
    cnt = [max(sum(1 for e in LADDER if e[0] == r and e[1] == c) for c in range(3)) for r in range(4)]
    RH = [max(4, n) * 23 + 24 for n in cnt]
    cols = ['a few passes', 'a run per part', 'training a model']
    cw = (W - x0 - 6) / 3
    rungs = [('Behaviour', 'a rule: inputs to outputs'), ('Representation', 'present and readable'),
             ('Mechanism: parts', 'this part is needed or enough'), ('Mechanism: whole', 'these parts, connected, do it')]
    Y = {3: top}
    for r in (2, 1, 0):
        Y[r] = Y[r + 1] + RH[r + 1]
    H = Y[0] + RH[0] + 40
    s = ['<svg viewBox="0 0 %d %d" role="img" aria-label="Lesson 1 claim ladder with the course methods placed on it by rung and cost">' % (W, H)]
    for c, t in enumerate(cols):
        s.append('<text x="%.1f" y="18" text-anchor="middle" font-size="12" font-weight="600" fill="var(--mute)">%s</text>' % (x0 + c * cw + cw / 2, t))
    s.append('<text x="%.1f" y="34" text-anchor="middle" font-size="11" fill="var(--mute)">cheaper on the left; higher up, a stronger claim</text>' % (x0 + 1.5 * cw))
    for r, (name, sub) in enumerate(rungs):
        y = Y[r]
        s.append('<rect x="2" y="%d" width="%d" height="%d" rx="8" fill="%s" stroke="var(--line)"/>' % (y, W - 4, RH[r] - 8, 'var(--soft)' if r % 2 == 0 else 'var(--card)'))
        nm = name.split(':')
        s.append('<text x="10" y="%d" font-size="12.5" font-weight="700" fill="var(--ink)">%s</text>' % (y + 20, nm[0] + (':' if len(nm) > 1 else '')))
        if len(nm) > 1:
            s.append('<text x="10" y="%d" font-size="12.5" font-weight="700" fill="var(--ink)">%s</text>' % (y + 36, nm[1].strip()))
        lines, cur = [], ''
        for w in sub.split(' '):
            if cur and len(cur) + len(w) > 14:
                lines.append(cur.strip()); cur = ''
            cur += w + ' '
        lines.append(cur.strip())
        for k, l in enumerate(lines):
            s.append('<text x="10" y="%d" font-size="10.5" fill="var(--mute)">%s</text>' % (y + 56 + k * 13, l))
        for c in range(3):
            chips = [e for e in LADDER if e[0] == r and e[1] == c]
            for k, (_, _, lab, les, rows) in enumerate(chips):
                st = ladder_style(rows, R)
                bw = cw - 8
                bx = x0 + c * cw + 4
                by = y + 6 + k * 23
                stroke = {'c': 'var(--good)', 'm': 'var(--acc)', 'n': 'var(--mute)'}[st]
                dash = ' stroke-dasharray="3 2"' if st == 'n' else ''
                s.append('<rect x="%.1f" y="%d" width="%.1f" height="20" rx="6" fill="var(--card)" stroke="%s" stroke-width="1.6"%s/>' % (bx, by, bw, stroke, dash))
                s.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="10.5" fill="var(--ink)">%s <tspan fill="var(--mute)">%s</tspan></text>' % (bx + bw / 2, by + 14, lab, les))
    yk = Y[0] + RH[0] + 14
    for k, (st, t) in enumerate([('c', 'held up against its control'), ('m', 'partly held up'), ('n', 'caught by its control')]):
        stroke = {'c': 'var(--good)', 'm': 'var(--acc)', 'n': 'var(--mute)'}[st]
        dash = ' stroke-dasharray="3 2"' if st == 'n' else ''
        xk = 8 + k * 198
        s.append('<rect x="%d" y="%d" width="22" height="14" rx="4" fill="var(--card)" stroke="%s" stroke-width="1.6"%s/>' % (xk, yk, stroke, dash))
        s.append('<text x="%d" y="%d" font-size="11" fill="var(--ink)">%s</text>' % (xk + 28, yk + 11, t))
    s.append('</svg>')
    return '\n'.join(s)


# Fig. 3: the course's head-to-head results, a dictionary (or stand-in) against a simple reader or the model itself.
# Ranges over seeds 0, 1, 2 of magpie, from the lessons named (see the section's text and sources line).
H2H = [
    ('Country of a town, new wordings (L11)', [('probe on the 384 numbers', 0.94, 0.96, 'n'), ('all 1,536 neurons', 0.84, 0.95, 'n'), ('all 3,072 latents', 0.75, 0.84, 'd')]),
    ('Answers turned to Vesk, alpha 0.5 (L13)', [('difference in means', 0.91, 0.99, 'n'), ('the Vesk latent', 0.00, 0.29, 'd')]),
    ('Known countries answered (L12)', [('magpie itself', 0.99, 0.99, 'n'), ('transcoder replacement', 0.54, 0.62, 'd')]),
    ('Share of 48 towns with a reader at the bar (L10)', [('probe', 15 / 48, 17 / 48, 'n'), ('autoencoder latent', 0.0, 0.0, 'd')]),
]


def fig3():
    """Fig. 3, dictionaries against simple readers and the model, on magpie."""
    W, x0, x1 = 600, 196, 580
    rows = sum(len(b) for _, b in H2H) + len(H2H)
    H = 30 + rows * 21 + 44
    s = ['<svg viewBox="0 0 %d %d" role="img" aria-label="Dictionaries against simple readers on magpie: ranges over three seeds">' % (W, H)]
    X = lambda v: x0 + v * (x1 - x0)
    for v in [0, 0.25, 0.5, 0.75, 1.0]:
        s.append('<line x1="%.1f" y1="22" x2="%.1f" y2="%d" stroke="var(--line)"/>' % (X(v), X(v), H - 36))
        s.append('<text x="%.1f" y="16" text-anchor="middle" font-size="10.5" fill="var(--mute)">%s</text>' % (X(v), ('%.2f' % v).rstrip('0').rstrip('.') if v not in (0, 1) else str(int(v))))
    y = 30
    for title, bars in H2H:
        s.append('<text x="4" y="%d" font-size="11.5" font-weight="700" fill="var(--ink)">%s</text>' % (y + 12, title))
        y += 21
        for lab, lo, hi, kind in bars:
            col = 'var(--acc)' if kind == 'd' else 'var(--good)'
            s.append('<text x="%d" y="%d" text-anchor="end" font-size="11" fill="var(--ink)">%s</text>' % (x0 - 8, y + 11, lab))
            if hi - lo < 0.004:
                s.append('<circle cx="%.1f" cy="%d" r="4.5" fill="%s"/>' % (X(lo), y + 7, col))
            else:
                s.append('<rect x="%.1f" y="%d" width="%.1f" height="9" rx="4" fill="%s"/>' % (X(lo), y + 3, X(hi) - X(lo), col))
            y += 21
    yk = H - 22
    s.append('<rect x="8" y="%d" width="18" height="9" rx="4" fill="var(--good)"/><text x="32" y="%d" font-size="11" fill="var(--ink)">the model, or a reader of its native numbers</text>' % (yk, yk + 9))
    s.append('<rect x="322" y="%d" width="18" height="9" rx="4" fill="var(--acc)"/><text x="346" y="%d" font-size="11" fill="var(--ink)">a dictionary or stand-in</text>' % (yk, yk + 9))
    s.append('</svg>')
    return '\n'.join(s)
