"""The prompts of parts B and C (CPU): cut passages, the short answer, the fixed beginning. Writes ~/kb_data/rag/l20/prompts.json and out/fixed.txt.
The three passages of a claim: lesson 8's kept lists (merged list, first ten in the large reranker's order)."""
import re
from common import *
three = json.load(open(W.path('..', 'l8', 'wren_merged.json')))['three']; three = {q: three[q]['10'] for q in s.test}
m = W.encoder('minilm')
def cut(q, d, n=3):
    """Title and the n sentences closest to the claim, in the abstract's own order; sentences that are left out leave no trace."""
    z = [x.strip() for x in s.sentences[d]]; c = W.encode(m, z) @ W.encode(m, [s.claims[q]])[0]; keep_ = sorted(np.argsort(-c, kind='stable')[:n]); return s.docs[d]['title'], ' '.join(z[i] for i in keep_)
def shorten(p):
    a = 'Answer in one or two sentences, starting with "Supported", "Contradicted" or "Unable to answer based on given passages", and name the passage you rely on.'
    b = 'Answer with "Supported", "Contradicted" or "Unable to answer", then the number of the passage you rely on, and nothing else.'
    assert p.count(a) == 1; return p.replace(a, b)
# the fixed beginning: rules and six solved examples (two of each kind) from training claims
r = random.Random(20); ev = {'SUPPORT': 'Supported', 'CONTRADICT': 'Contradicted'}
pick = lambda k: r.sample([q for q in OTHER if s.label(q) == k and 900 < len(s.texts[(list(s.evidence[q]) or list(s.rel[q]))[0]]) < 1500], 2)
ex = [q for t in zip(*(pick(k) for k in ('SUPPORT', 'CONTRADICT', 'NEI'))) for q in t]
def solved(i, q):
    d = (list(s.evidence[q]) or list(s.rel[q]))[0]; l = s.label(q)
    if l == 'NEI': a = 'Unable to answer based on given passages. Passage 1 does not say whether the claim is true.'
    else: x = s.sentences[d][s.evidence[q][d][0]['sentences'][0]].strip(); a = f'{ev[l]}. Passage 1 says: "{x}"'
    return f'Example {i}\nClaim: {s.claims[q]}\npassage 1: {s.docs[d]["title"]}. {s.docs[d]["text"]}\nAnswer: {a}'
FIXED = ('You check scientific claims against passages from a library.\n\nRules:\n- Answer in one or two sentences, starting with "Supported", "Contradicted" or "Unable to answer based on given passages", and name the passage you rely on.\n'
  '- Use only the passages that belong to the claim, never what you remember.\n- If the passages do not settle the claim, say that you are unable to answer.\n- Look at who or what is compared, and at the direction: more or less, with or without.\n\n' + '\n\n'.join(solved(i, q) for i, q in enumerate(ex, 1)))
P = lambda ids: '\n\n'.join(f'passage {i}: {t}. {x}' for i, (t, x) in enumerate(passages(ids), 1))
def fixed_first(q): return f'{FIXED}\n\nNow the claim to check, with its three passages.\n{P(three[q])}\n\nClaim: {s.claims[q]}\nAnswer:'
def claim_first(q): return f'Claim to check: {s.claims[q]}\n\n{FIXED}\n\nNow the three passages for the claim to check, which stands at the top.\n{P(three[q])}\n\nAnswer:'
out = {}
for q in s.test:
    i = three[q]; b = prompt(q, i)
    out[q] = {'three': i, 'as it was': b, 'one passage': prompt(q, i[:1]), 'cut passages': W.prompt(s.claims[q], [cut(q, d) for d in i], 3), 'short answer': shorten(b), 'fixed first': fixed_first(q), 'claim first': claim_first(q)}
keep('prompts', {'examples': ex, 'prompts': out}); open(f'{OUT}/fixed.txt', 'w').write(FIXED + '\n')
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained(W.snapshot(*W.GENERATOR)); n = lambda x: len(tok(x)['input_ids'])
print('fixed beginning', n(FIXED), 'tokens;', {k: round(np.mean([n(out[q][k]) for q in s.test[:60]])) for k in ('as it was', 'one passage', 'cut passages', 'short answer', 'fixed first', 'claim first')}); print(out['1270']['cut passages'][:1500]); print(ex)
