"""Counts on the public puzzles (Apache-2.0; ARC-AGI commit 3990304, ARC-AGI-2 commit f3283f7). usage: python3 count.py <ARC-AGI/data> <ARC-AGI-2/data>; writes out/counts.json
hand back: the test input is handed back as the answer (only grids whose output has the input's size). search: search.py's 216 chains on every puzzle."""
import glob, json, os, sys
H = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, H); from search import search, run
load = lambda d: {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(d + '/*.json'))}
sets = {'arc1_training': load(sys.argv[1] + '/training'), 'arc1_evaluation': load(sys.argv[1] + '/evaluation'), 'arc2_evaluation': load(sys.argv[2] + '/evaluation')}
out = {}
for name, S in sets.items():
    share = []
    for t in S.values():
        for p in t['test']:
            a, b = p['input'], p['output']
            if (len(a), len(a[0])) == (len(b), len(b[0])): share.append(sum(x == y for r, q in zip(a, b) for x, y in zip(r, q)) / (len(b) * len(b[0])))
    found, solved = [], []
    for k, t in S.items():
        n, chain = search([(p['input'], p['output']) for p in t['train']])
        if chain: found.append(k); solved += [[k, n, ' '.join(chain)]] if all(run(chain, p['input']) == p['output'] for p in t['test']) else []
    out[name] = dict(puzzles=len(S), test_grids=sum(len(t['test']) for t in S.values()), three_examples=sum(len(t['train']) == 3 for t in S.values()), examples=[min(len(t['train']) for t in S.values()), max(len(t['train']) for t in S.values())],
                     hand_back=dict(grids=len(share), mean_cells=round(100 * sum(share) / len(share), 1), from_90=sum(s >= .9 for s in share), exact=sum(s == 1 for s in share)), search=dict(found=len(found), solved=solved))
json.dump(out, open(H + '/out/counts.json', 'w'), indent=1); print(json.dumps(out)[:1500])
