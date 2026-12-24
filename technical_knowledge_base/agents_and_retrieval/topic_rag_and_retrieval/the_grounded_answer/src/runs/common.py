"""What every script of lesson 13's runs shares: the claims, the merged lists, the prompts, the reading of an answer. CPU only.
Large files: ~/kb_data/rag/l13 (answers). Usage: import common as C"""
import json, os, random, re, sys
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(f'{H}/../../..'); sys.path[:0] = [f'{T}/src/world', f'{T}/src/lesson0']
import numpy as np, ragw as W, training_claims as TC
s = W.scifact(); BIG = os.path.abspath(W.path('..', 'l13')); os.makedirs(BIG, exist_ok=True)
A = s.answerable; NO = [q for q in s.test if s.label(q) == 'NEI']
# ---- claims: the writing set (90) and the second set
def split():
    test_abs = {d for q in s.test for d in s.rel[q]}; ev = TC.sets()[2]; none = [q for q in s.train if s.label(q) == 'NEI' and not set(s.rel[q]) & test_abs]
    r = random.Random(13); wr = []
    for pool in ([q for q in ev if s.label(q) == 'SUPPORT'], [q for q in ev if s.label(q) == 'CONTRADICT'], none): wr += r.sample(pool, 30)
    used = {d for q in wr for d in s.rel[q]}; rest = lambda l: [q for q in l if q not in set(wr) and not set(s.rel[q]) & used]
    return wr, rest(ev), rest(none)
WRITING, EV2, NO2 = split()
# ---- the merged list: the world's own for test claims, the same steps for training claims
def merged():
    p = f'{BIG}/merged.json'
    if os.path.exists(p): return json.load(open(p))
    run = W.run('scifact', 'rrf-minilm'); bm = W.BM25(s.texts); ids, X = W.vectors('scifact', 'minilm', 'docs'); qi, Q = W.vectors('scifact', 'minilm', 'claims'); at = {q: i for i, q in enumerate(qi)}
    def lst(q): return [d for d, _ in W.rrf([[d for d, _ in bm.search(s.claims[q], 1000)], [d for d, _ in W.search(Q[[at[q]]], X, ids)[0]]])]
    for q in s.test[:40]: assert lst(q)[:20] == [d for d, _ in run[q]][:20], q
    out = {q: [d for d, _ in run[q]] for q in s.test} | {q: lst(q) for q in WRITING + EV2 + NO2}; json.dump(out, open(p, 'w')); return out
def passages(ids): return [(s.docs[d]['title'], s.docs[d]['text']) for d in ids]
def gold(q): return [d for d in s.rel[q] if d in s.evidence[q]] or list(s.rel[q])       # marked abstracts that hold evidence
# ---- prompts
def block(ps): return '\n\n'.join(f'[{i}] {t}\n{x.strip()}' for i, (t, x) in enumerate(ps, 1))
QUOTE = 'Quote: "one sentence copied word for word from a passage" [number of the passage]'
COMPARE = 'Comparison: one sentence that says how the quote and the claim agree or differ'
VERDICT = 'Verdict: Supported, Contradicted or Unable to answer'
RULE = 'If no passage settles the claim, write "Quote: none" and "Verdict: Unable to answer".'
RULES = {'may': RULE, 'strict': 'Write "Supported" or "Contradicted" only if a passage says so directly. In all other cases, and whenever you are in doubt, write "Quote: none" and "Verdict: Unable to answer".', 'must': ''}
LINES = ['Passage: the number of the one passage that settles the claim', 'Quote: the sentence of that passage that shows it, copied word for word', 'Comparison: one sentence. Does the quote say the same as the claim, or the opposite?', VERDICT]
RULES4 = {'may': 'If no passage settles the claim, write "Passage: none", "Quote: none" and "Verdict: Unable to answer".', 'must': '',
          'strict': 'Write "Supported" or "Contradicted" only if a passage says so directly. In all other cases, and whenever you are in doubt, write "Passage: none", "Quote: none" and "Verdict: Unable to answer".'}
def new(claim, ps, rule='may', first=False, wording='E'):
    if wording in 'EF':                                                             # added after the four wordings: the number gets a line of its own
        l = list(LINES)
        if wording == 'F': l[2] = COMPARE
        if rule == 'must': l[3] = 'Verdict: Supported or Contradicted'
        if first: l = [l[3], *l[:3]]
        return f'Check a scientific claim against the numbered passages. Use only the passages.\n\nPassages:\n{block(ps)}\n\nClaim: {claim}\n\nAnswer in four lines:\n' + '\n'.join(l) + (f'\n{RULES4[rule]}' if RULES4[rule] else '')
    form = [QUOTE, COMPARE, VERDICT if rule != 'must' else 'Verdict: Supported or Contradicted']
    if first: form = [form[2], form[0], form[1]]
    form = '\n'.join(form); r = ('\n' + RULES[rule]) if RULES[rule] else ''; b = block(ps)
    if wording == 'A': return f'Check a scientific claim against the numbered passages. Use only the passages.\n\nPassages:\n{b}\n\nClaim: {claim}\n\nAnswer in three lines:\n{form}{r}'
    if wording == 'B': return f'Is this claim supported or contradicted by the passages below? Use only the passages.\nClaim: {claim}\n\nAnswer in three lines:\n{form}{r}\n\nPassages:\n{b}'
    if wording == 'C': return f'Check a scientific claim against the numbered passages. Use only the passages.\n\nPassages:\n{b}\n\nClaim: {claim}\n\nAnswer in three lines:\n{form.replace(COMPARE, "Comparison: one sentence. Does the quote say the same as the claim, or the opposite?")}{r}'
    if wording == 'D': return f'Check a scientific claim against the numbered passages. Use only the passages.\n\nPassages:\n{b}\n\nClaim: {claim}\n\nAnswer in three lines:\n{form}{r}\nLook at who or what is compared, and at the direction: more or less, with or without.'
    raise ValueError(wording)
def old(claim, ps): return W.prompt(claim, ps, len(ps))
def read(a):
    """The three lines of an answer: {'verdict', 'quote', 'cite'}; verdict SUPPORT, CONTRADICT, NEI or OTHER."""
    v = re.search(r'verdict\W*\s*(supported|contradicted|unable)', a, re.I); v = {'supported': 'SUPPORT', 'contradicted': 'CONTRADICT', 'unable': 'NEI'}[v.group(1).lower()] if v else 'OTHER'
    m = re.search(r'quote:\s*(.*?)(?=\n\s*(?:comparison|verdict)|\Z)', a, re.I | re.S); line = m.group(1).strip() if m else ''
    c = [int(x) for x in re.findall(r'\[(\d+)\]', line)]; n = re.search(r'^\W*passage\W*\s*(.*)$', a, re.I | re.M)
    if n: c = [int(x) for x in re.findall(r'\d+', n.group(1))]
    t = re.sub(r'\s*\[\d+\]\.?\s*$', '', line).strip().strip('"\u201c\u201d').strip()
    return {'verdict': v, 'quote': '' if t.lower().strip('. ') in ('none', '') else t, 'cite': c}
norm = lambda x: ' '.join(re.findall(r'[a-z0-9\u0370-\u03ff]+', x.lower()))
# ---- ranges
def linked(C):
    up = {}
    def top(x):
        while up.setdefault(x, x) != x: x = up[x]
        return x
    for q in C:
        for x in s.rel[q]: up[top(('d', x))] = top(('q', q))
    j = {}; return np.array([j.setdefault(top(('q', q)), len(j)) for q in C])
def ranges(C, a, b, n=10000):
    """b minus a over the claims C (two dictionaries of 0 and 1): plain and linked 95% ranges, in claims of 100."""
    x = np.array([float(b[q]) - float(a[q]) for q in C]); out = {'diff': round(100 * x.mean(), 1), 'gained': int((x > 0).sum()), 'lost': int((x < 0).sum()), 'of': len(C)}
    for name, g in (('plain', np.arange(len(C))), ('linked', linked(C))):
        k = g.max() + 1; r = np.random.default_rng(0); w = np.stack([np.bincount(r.integers(0, k, k), minlength=k)[g] for _ in range(n)]).astype(float); out[name] = [round(100 * float(v), 1) for v in np.percentile(w @ x / w.sum(1), [2.5, 97.5])]
    return out
