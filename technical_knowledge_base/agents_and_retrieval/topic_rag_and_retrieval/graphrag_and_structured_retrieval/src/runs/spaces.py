"""What if names that differ only in a space were one thing, on top of rule 2? How many names that would join, and 40 random pairs to read (out/spaces.json)."""
import collections, json, random
import graph as G; from names import Names
N = Names(G.load('scifact'), 'scifact', 2); K = sorted(set(N.key.values())); g = collections.defaultdict(list)
for k in K: g[k.replace(' ', '')].append(k)
P = [v for v in g.values() if len(v) > 1]; json.dump({'things': len(K), 'things left': len(g), 'pairs': [v[:2] for v in random.Random(17).sample(P, 40)], 'sets joined': len(P)}, open('out/spaces.json', 'w'), indent=1, ensure_ascii=False); print(len(K), len(g), len(P)); print([v[:2] for v in random.Random(17).sample(P, 40)])
