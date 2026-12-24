"""Questions and library from HotpotQA's development set (PLAN.md, Data). CPU. Writes <BIG>/hotpot_questions.json, hotpot_library.jsonl and out/sets.json."""
import random, collections, re
from library import *
import pandas as pd
V = pd.read_parquet(W.path('raw', 'hotpotqa', 'distractor_validation.parquet')); rows = [V.iloc[i] for i in range(len(V))]
gold = lambda r: list(dict.fromkeys(r['supporting_facts']['title'])); L15 = os.path.expanduser('~/kb_data/rag/l15/data'); old = [r for n in ('train', 'dev', 'test', 'final') for r in json.load(open(f'{L15}/{n}.json'))]
order = list(range(len(V))); random.Random(0).shuffle(order); world = {rows[i]['id'] for i in order[:1000]}
nq = lambda s: ' '.join(re.sub(r'[^\w\s]', ' ', s.lower()).split()); ids, par, asked = {r['id'] for r in old}, {t for r in old for t in r['gold']}, {nq(r['question']) for r in old}
free = [r for r in rows if r['id'] not in ids | world and len(gold(r)) == 2 and nq(r['question']) not in asked and not set(gold(r)) & par]; random.Random(14).shuffle(free); out = {'count': [], 'practice': []}
for kind in ('bridge', 'comparison'):
    k = [r for r in free if r['type'] == kind]; f = lambda r: {'id': r['id'], 'question': r['question'].strip(), 'answer': r['answer'], 'type': kind, 'gold': gold(r)}; out['count'] += [f(r) for r in k[:200]]; out['practice'] += [f(r) for r in k[200:240]]
lib = {}
for r in rows:
    for t, s in zip(r['context']['title'], r['context']['sentences']): lib.setdefault(t, ''.join(s).strip())
assert all(t in lib for q in out['count'] + out['practice'] for t in q['gold']) and len({q['id'] for q in out['count'] + out['practice']}) == 480
json.dump(out, open(f'{BIG}/hotpot_questions.json', 'w'), indent=1); open(f'{BIG}/hotpot_library.jsonl', 'w').writelines(json.dumps({'id': t, 'title': t, 'text': x}, ensure_ascii=False) + '\n' for t, x in lib.items())
n = sorted(len(x.split()) for x in lib.values()); json.dump({'development questions': len(V), 'free': dict(collections.Counter(r['type'] for r in free)), 'counted': 400, 'practice': 80, 'yes or no, counted': {k: sum(q['answer'].lower() in ('yes', 'no') for q in out['count'] if q['type'] == k) for k in ('bridge', 'comparison')}, 'paragraphs': len(lib), 'words, median': n[len(n) // 2], 'words, 95 of 100 below': n[int(.95 * len(n))]}, open(HERE + '/out/sets.json', 'w'), indent=1); print(open(HERE + '/out/sets.json').read())
