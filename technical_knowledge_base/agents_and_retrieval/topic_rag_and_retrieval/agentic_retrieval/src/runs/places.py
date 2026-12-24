"""For the 200 bridge and 200 comparison questions: how far down one search with the question itself has both marked paragraphs (words, meaning, joined), the opening question on its own, and the time to build each part of the index. Writes out/places.json. CPU."""
import statistics as st, time
from library import *
lib = Library('hotpot'); Q = json.load(open(BIG + '/hotpot_questions.json'))['count']; o = {'both within': {}, 'one within': {}}; at = lambda L, d: L.index(d) + 1 if d in L else None
R = {}
for q in Q: L = [d for d, _ in W.rrf([lib.words(q['question']), lib.meaning(q['question'])], depth=2000)]; R[q['id']] = [at(L, g) for g in q['gold']]
for t in ('bridge', 'comparison'):
    P = [R[q['id']] for q in Q if q['type'] == t]; o['both within'][t] = {k: sum(all(x and x <= k for x in p) for p in P) for k in (3, 6, 15, 50, 100, 1000)}; o['one within'][t] = {k: sum(any(x and x <= k for x in p) for p in P) for k in (3, 6, 15, 50, 100, 1000)}
b = next(q for q in Q if 'Bennett Hill' in q['question']); o['opening'] = {'question': b, 'places joined': R[b['id']], 'by words': [at(lib.words(b['question'], 66581), g) for g in b['gold']], 'by meaning': [at(lib.meaning(b['question'], 66580), g) for g in b['gold']]}
q2 = 'New Scotland 2010 population'; o['opening']['second query'] = [at(lib.words(q2, 66581), 'New Scotland, New York'), at(lib.meaning(q2), 'New Scotland, New York')]
json.dump(o, open(HERE + '/out/places.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(o, indent=1, ensure_ascii=False))
