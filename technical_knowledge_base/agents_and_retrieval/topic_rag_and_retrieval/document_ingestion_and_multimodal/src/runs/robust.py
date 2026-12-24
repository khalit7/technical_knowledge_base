"""Step 5, after the first review. Do the results stand when a rule or the wording is changed? The rule for a kept cell as first written and with each later change alone; the search when a question names only row and column;
the looser count with three pages; the pages with a plus-minus sign whose text layer loses it. CPU. Writes robust.json. Run with ~/kb_data/rag/venv."""
import sys
import numpy as np
import common
from common import *
sys.path.insert(0, os.path.join(HERE, '../../../src/world'))
import ragw as W
P = [p for p in load('pages.json') if p['set'] == 'test']; Q = [(p, q) for p in P for q in p['questions']]; O = {}
R = {f'{r} {v}': load(f'read/{r}_{v}.json') for r in READERS for v in VERSIONS}; T = {'truth': {p['id']: p['truth'] for p in P}} | {k: {p['id']: x[p['id']]['text'] for p in P} for k, x in R.items()}
# 1. the rule for a kept cell: same = amendment 3 (names spelt a little differently), latex = amendment 6
class Never:                                                                                          # difflib and containment switched off: only the word rule is left
    def SequenceMatcher(*a, **k): return type('N', (), {'ratio': lambda s: 0})()
real, tex = common.difflib, common.latex; src = open(os.path.join(HERE, 'common.py')).read(); i = src.index('def cell_kept'); j = src.index('def shingles'); ns = dict(vars(common)); a = "len(a) > 3 and (a in b or"; assert src.count(a) == 1
exec(src[i:j].replace(a, "False and (a in b or"), ns); first = ns['cell_kept']; O['cells'] = {}
for k in ('docling digital', 'docling scan', 'lighton digital', 'lighton scan', 'qwen digital', 'qwen scan'):
    r = {}
    for name, f, tx in (('as first written', first, 0), ('names looser', common.cell_kept, 0), ('final', common.cell_kept, 1)):
        g = {i: common.tables(t if tx else t.replace('\\begin{tabular', '')) for i, t in T[k].items()}; r[name] = int(sum(f(g[p['id']], q) for p, q in Q))
    O['cells'][k] = r; print(k, r)
# 2. the search, when the question does not quote the table's title
O['search, row and column only'] = {}
for k in ('truth', 'pypdf digital', 'pdfplumber digital', 'docling digital', 'docling scan', 'lighton digital', 'lighton scan'):
    b = W.BM25({i: norm(re.sub(r'</?(table|tr|td|th|thead|tbody)[^>]*>', ' ', t)) for i, t in T[k].items()}); O['search, row and column only'][k] = sum([i for i, _ in b.search(f'What is the value in the row "{q["row"]}" and the column "{q["col"]}"?', 10)][:1] == [p['id']] for p, q in Q)
print(O['search, row and column only'])
# 3. three pages, looser count
A = load('answers_searched.json'); paper = np.array([p['paper'] for p, _ in Q]); G = np.unique(paper); IDX = [np.flatnonzero(paper == g) for g in G]; DRAW = np.random.default_rng(0).integers(0, len(G), (10000, len(G)))
def loose(k): return np.array([(lambda n, v: bool(n) and n == v[:len(n)])(numbers(A[k][q['id']]['answer']), numbers(q['value'])) for _, q in Q], float)
x, y = loose('lighton digital, searched'), loose('truth, searched'); d = x - y; s = np.array([d[i].sum() for i in IDX]); n = np.array([len(i) for i in IDX]); b = s[DRAW].sum(1) / n[DRAW].sum(1)
O['three pages, looser count'] = {'lighton digital': int(x.sum()), 'truth': int(y.sum()), 'difference': [round(float(d.mean()), 4), *(round(float(np.percentile(b, c)), 4) for c in (2.5, 97.5))]}; print(O['three pages, looser count'])
# 4. how rare is the fault of the page we follow?
pm = [(p['truth'].count('±'), p['layer'].count('±')) for p in P]; O['plus-minus'] = {'pages with one': sum(a > 0 for a, _ in pm), 'more than half gone in the text layer': sum(a > 0 and b < a / 2 for a, b in pm), 'all gone': sum(a > 0 and b == 0 for a, b in pm)}; print(O['plus-minus'])
json.dump(O, open(os.path.join(HERE, 'robust.json'), 'w'), indent=1)
