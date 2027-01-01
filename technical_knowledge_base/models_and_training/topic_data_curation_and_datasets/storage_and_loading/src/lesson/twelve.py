"""Packing of the twelve figure documents (seed-0 order) and the count of documents cut by concatenation on the whole run.
Writes ../work/twelve.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from docmask import W
import world, tokens, pack
T = 1024; st = np.fromfile(world.path("tok", "fineweb") + ".idx", dtype=np.int64)
lens = [int(st[d + 1] - st[d]) for d in pack.order(st, 0)[:12]]
pad = sum(-(-l // T) for l in lens)
tot = sum(lens); cc = -(-tot // T)
# best-fit decreasing on chunks
items = []
for i, l in enumerate(lens):
    for k in range(0, l, T): items.append((min(T, l - k), i, k > 0))
order = sorted(range(len(items)), key=lambda j: -items[j][0])
bins = []
for j in order:
    s = items[j][0]; best = None
    for b, (room, _) in enumerate(bins):
        if room >= s and (best is None or room < bins[best][0]): best = b
    if best is None: bins.append([T, []]); best = len(bins) - 1
    bins[best][0] -= s; bins[best][1].append(j)
bf = [[items[j] for j in sorted(b[1])] for b in bins]
# concat cuts on the twelve: boundaries inside documents
cuts12 = 0; pos = 0
for l in lens:
    a, b = pos, pos + l
    cuts12 += sum(1 for r in range(1, cc) if a < r * T < b); pos = b
# whole run, seed 0: windows whose boundary falls inside a document
data, _ = tokens.stream("fineweb", 4882 * 32 * T + 1, 0)
nW = 4882 * 32
prev_last = data[np.arange(1, nW) * T - 1]
cut_run = int((prev_last != 0).sum())
out = dict(lens=lens, total=tot, pad_windows=pad, pad_real=tot / (pad * T), concat_windows=cc, concat_real_full=tot / (cc * T),
           concat_cut_docs=cuts12, bestfit_windows=len(bf), bestfit_bins=bf, bestfit_cut_docs=sum(1 for l in lens if l > T),
           run_boundaries=nW - 1, run_boundaries_inside_doc=cut_run)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "work", "twelve.json"), "w"), indent=1)
print({k: v for k, v in out.items() if k != "bestfit_bins"}); print(bf)
