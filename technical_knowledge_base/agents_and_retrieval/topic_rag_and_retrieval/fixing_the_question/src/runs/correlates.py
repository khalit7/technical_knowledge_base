"""Section 3: which word of "CR correlates with elevated methylation age" helped? The place of the marked abstract by BM25 for the claim, for wren's wording and with one word changed at a time; how often each word stands in the abstract. A look after the results. CPU. Writes out/correlates.json"""
from common import *
s, S = sets(); g = '22038539'; bm = W.BM25(s.texts); t = s.texts[g].lower(); assert g in s.rel['212']
def place(q): l = [d for d, _ in bm.search(q, 1000)]; return l.index(g) + 1
Q = {'the claim': s.claims['212'], "wren's wording": 'CR correlates with elevated methylation age.', 'only the verb changed': 'CR correlates with higher methylation age.', 'only higher changed': 'CR is associated with elevated methylation age.'}
write('correlates', {'places': {k: [q, place(q)] for k, q in Q.items()}, 'times in the abstract': {w: len(re.findall(rf'\b{w}\b', t)) for w in ('correlates', 'correlated', 'elevated', 'linked', 'higher')}, 'abstracts with correlates': sum(bool(re.search(r'\bcorrelates\b', x.lower())) for x in s.texts.values())}); print(json.dumps(read('correlates'), indent=1))
