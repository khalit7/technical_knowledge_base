"""Sections 3c to 3e of PLAN.md. `followups2.py prompts` writes typed.prompts.jsonl for generate.py; without an argument: searches and counts. CPU. Writes out/followups2.json"""
from common import *
from ask import follow, switched
F = json.load(open(BIG + '/followups.json')); C, Q = F['chunks'], F['count']; V = {p['id']: p for v in json.load(open(BIG + '/quac/val.json'))['data'] for p in v['paragraphs']}; n_ = lambda t: ' '.join(t.lower().split()).strip(' ?.')
def earlier(q, typed=False):
    """every question before this follow-up, as QuAC has them; the first one as QReCC's editors have it, unless typed"""
    a = [x['question'] for x in V[q['doc']]['qas']]; j = next(i for i, x in enumerate(a) if n_(x) == n_(q['question'])); return (a[:1] if typed else q['context'][:1]) + a[1:j]
T = [dict(q, id='typed-' + q['id'], context=[earlier(q, True)[0]] + q['context'][1:]) for q in Q]; TS = [dict(q, id='typedswitched-' + q['id']) for q in switched(T)]
if sys.argv[1:] == ['prompts']:
    with open(BIG + '/typed.prompts.jsonl', 'w') as f: [f.write(json.dumps(r) + '\n') for r in follow(T) + follow(TS)]
    print(len(T) + len(TS), 'prompts'); print(follow(T)[0]['prompt'][-700:]); sys.exit()
import torch; torch.set_num_threads(4)
o = list(range(len(Q))); random.Random(6).shuffle(o); prev = {o[n]: o[(n + 1) % len(o)] for n in range(len(o))}; A = answers('typed'); old = json.load(open(BIG + '/followups_places.json'))['place']; j = lambda *x: ' '.join(sum(x, []))
front = lambda n, typed: earlier(Q[prev[n]], typed) + [Q[prev[n]]['question']]
kinds = {'pasted': [j(earlier(q), [q['question']]) for q in Q], 'switched, pasted': [j(front(n, False), earlier(q), [q['question']]) for n, q in enumerate(Q)], 'typed, pasted': [j(earlier(q, True), [q['question']]) for q in Q], 'typed, switched, pasted': [j(front(n, True), earlier(q, True), [q['question']]) for n, q in enumerate(Q)], **{k: [j(q['context'], [q['question']]) for q in z] for k, z in (('all pasted', Q), ('switched, all pasted', switched(Q)), ('typed, all pasted', T), ('typed, switched, all pasted', TS))}, 'typed, wren': [A['follow|' + q['id']] for q in T], 'typed, switched, wren': [A['follow|' + q['id']] for q in TS]}
texts = {str(i): c['head'] + '. ' + c['text'].replace('CANNOTANSWER', '').strip() for i, c in enumerate(C)}; ids = list(texts); bm = W.BM25(texts); M = W.encoder('minilm'); X = W.encode(M, list(texts.values())); H = {k: np.array([x <= 3 for x in old[k]['merged']], float) for k in ('alone', 'wren', 'person', 'switched, wren')}
from transformers import AutoTokenizer
e = W.EMBEDDERS['minilm']; tok = AutoTokenizer.from_pretrained(W.snapshot(e['repo'], e['rev'])); one = {}
for k, ts in kinds.items():
    b = [[d for d, _ in bm.search(t, 1000)] for t in ts]; v = [[d for d, _ in l] for l in W.search(W.encode(M, ts), X, ids, 1000)]; one[k] = {n: sum(str(q['gold']) in l[:3] for l, q in zip(x, Q)) for n, x in (('bm25', b), ('minilm', v))} | {'over 256 tokens': sum(len(t) > 256 for t in tok(ts)['input_ids'])}; H[k] = np.array([str(q['gold']) in [d for d, _ in W.rrf([x, y], depth=100)][:3] for x, y, q in zip(b, v, Q)], float)
D = lambda a, b: [round(100 * x, 1) for x in rng(H[b] - H[a])] + [int((H[b] > H[a]).sum()), int((H[b] < H[a]).sum())]
wn = lambda t: ' '.join(re.findall(r'\w+', t.lower())); ans = answers('followups'); same = [wn(ans['follow|' + q['id']]) == wn(q['question']) for q in Q]; ps = [wn(q['person']) == wn(q['question']) for q in Q]
out = {'questions': len(Q), 'found': {k: int(v.sum()) for k, v in H.items()}, 'diff per 100': {f'{a} -> {b}': D(a, b) for a, b in (('alone', 'wren'), ('wren', 'pasted'), ('switched, pasted', 'switched, wren'), ('typed, pasted', 'typed, wren'), ('alone', 'typed, wren'), ('typed, switched, pasted', 'typed, switched, wren'), ('typed, wren', 'wren'), ('typed, wren', 'typed, all pasted'), ('typed, switched, all pasted', 'typed, switched, wren'), ('alone', 'typed, all pasted'), ('wren', 'all pasted'), ('switched, all pasted', 'switched, wren'))}, 'each search alone': one, 'first question as in QuAC': sum(n_(q['context'][0]) == n_(earlier(q, True)[0]) for q in Q), 'wren left, the person changed': sum(a and not b for a, b in zip(same, ps)), 'earlier questions pasted': sum(len(earlier(q)) for q in Q)}
write('followups2', out); print(json.dumps(out, indent=0))
# the page's example and the follow-ups left as they were, both with the first question as really typed
i = next(n for n, q in enumerate(Q) if q['question'] == 'When did he die' and 'Coward' in q['context'][0]); g = lambda t: [d for d, _ in W.rrf([[d for d, _ in bm.search(t, 1000)], [d for d, _ in W.search(W.encode(M, [t]), X, ids, 1000)[0]]], depth=100)]
ex = {'context': T[i]['context'], 'question': Q[i]['question'], 'gold': C[Q[i]['gold']]['head'], 'answer': Q[i]['answer'], 'texts': {k: kinds[k][i] for k in ('typed, wren', 'typed, switched, wren')}, 'place': {}, 'top': {}}
for k, t in {'alone': Q[i]['question'], **{k: kinds[k][i] for k in ('typed, wren', 'typed, switched, wren', 'typed, all pasted', 'typed, switched, all pasted')}}.items(): l = g(t); ex['place'][k] = l.index(str(Q[i]['gold'])) + 1 if str(Q[i]['gold']) in l else None; ex['top'][k] = [C[int(d)]['head'] for d in l[:3]]
st = [wn(t) == wn(q['question']) for t, q in zip(kinds['typed, wren'], Q)]; out['typed: wren left, the person changed'] = [sum(st), sum(a and not b for a, b in zip(st, ps))]; out['example'] = ex; write('followups2', out)
print(json.dumps(ex, ensure_ascii=False, indent=0), out['typed: wren left, the person changed']); print([(q['question'], q['person']) for a, b, q in zip(st, ps, Q) if a and not b][:12])
