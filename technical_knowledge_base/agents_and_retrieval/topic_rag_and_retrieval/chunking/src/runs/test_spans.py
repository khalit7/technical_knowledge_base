"""Do the tokens that late.py averages cover exactly the text of the piece? For every piece of every cut of every paper, with the tokenizer of late.py's model
(and the same question for the word pieces of chunks.py). A piece cut inside a token takes that whole token: counted as "inside a token".
Also: does the code printed on the page (cut.py) cut the papers as chunks.own does? Run: ~/kb_data/rag/venv/bin/python -B test_spans.py > test_spans.out"""
import contextlib, io, late
from chunks import *
from transformers import AutoTokenizer
P, *_ = load(); t = AutoTokenizer.from_pretrained(W.snapshot(late.REPO, late.REV)); t.model_max_length = 10**9; bad = 0
O = {i: list(zip(*t(p.text, add_special_tokens=False, return_offsets_mapping=True)['offset_mapping'])) for i, p in P.items()}
for n, f in CUTS.items():
    k = inside = wrong = old = wp = 0
    for i, p in P.items():
        a, b = O[i]
        for c in f(p):
            k += 1; x, y = late.token_span(a, b, c); s, e = a[x], b[y - 1]; want = p.text[c[0]:c[1]].strip()
            if p.text[s:e].strip() != want:
                if p.text[max(s, c[0]):min(e, c[1])].strip() == want and b[x] > c[0] and a[y - 1] < c[1]: inside += 1
                else: wrong += 1
            old += bisect.bisect_left(a, c[0]) != x; u, v = bisect.bisect_left(p.a, c[0]), bisect.bisect_left(p.a, c[1]); wp += p.text[p.a[u]:p.b[v - 1]].strip() != want
    bad += wrong + wp; print(f'{n:22s} {k:6d} pieces, wrong {wrong}, cut inside a token {inside}; first token lost before the fix {old} ({100 * old / k:.0f}%); word pieces of chunks.py wrong {wp}', flush=True)
with contextlib.redirect_stdout(io.StringIO()): import cut
flat = lambda s: ''.join(s.split()); same = 0
for p in P.values(): same += [flat(x) for _, x in cut.cut([(s, p.text[a:b]) for a, b, s in p.paragraphs], 200)] == [flat(p.text[a:b]) for a, b in own(p, 200)]
print('papers that the printed code cuts exactly as chunks.own:', same, 'of', len(P)); sys.exit(bad > 0)
