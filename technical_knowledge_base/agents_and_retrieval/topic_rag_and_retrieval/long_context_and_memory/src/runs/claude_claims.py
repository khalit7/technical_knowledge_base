"""Part C2: Claude Sonnet 5.6 reads all 80 abstracts for the claims that wren got right with search and wrong with everything. Writes out/claude_claims.json"""
import common as C, claude_needles as K, json
W, s = C.W, C.s; a = C.answers('C'); J = C.jobs('C'); ok = lambda q, h: W.verdict(a[f'{q}|80|{h}']['answer']) == s.label(q)
if __name__ == '__main__':
    Q = [q for q in C.A if ok(q, 'search') and not ok(q, 'everything')]; assert len(Q) == 39; out = {}
    for q in Q:
        x = K.call(J[f'{q}|80|everything']['prompt'], 'You answer questions about a text.', note=f'claims {q}'); out[q] = {'label': s.label(q), 'verdict': W.verdict(x['answer'].replace('*', '')), 'answer': x['answer'], 'wren': W.verdict(a[f'{q}|80|everything']['answer'])}; print(q, out[q]['label'], out[q]['verdict'], flush=True)
    json.dump(out, open(f'{C.BIG}/claude_claims_answers.json', 'w'), ensure_ascii=False)
    C.write('claude_claims', {'of': 39, 'right': sum(v['label'] == v['verdict'] for v in out.values()), 'unable': sum(v['verdict'] == 'NEI' for v in out.values()), 'wren unable': sum(v['wren'] == 'NEI' for v in out.values()), 'claims': {q: {k: v[k] for k in ('label', 'verdict', 'wren')} for q, v in out.items()}})
