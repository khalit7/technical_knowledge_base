"""Step 2d. wren's BM25 over the 148 test pages of each condition, the question as the query; then with the paper's title in front of each page. Pages that share no word with the question are not returned. CPU.
Writes search.json {condition: {question id: [page ids, best first]}}; '<condition> + title' for the second. Run with ~/kb_data/rag/venv."""
import sys
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '../../../src/world'))
import ragw as W
from common import *
P = [p for p in load('pages.json') if p['set'] == 'test']; T = {'truth': {p['id']: p['truth'] for p in P}}
for r in READERS:
    for v in VERSIONS: x = load(f'read/{r}_{v}.json'); T[f'{r} {v}'] = {p['id']: x[p['id']]['text'] for p in P}
out = {}
for k, t in T.items():
    for extra in ('', ' + title'):
        b = W.BM25({p['id']: norm((p['title'] + '\n' if extra else '') + re.sub(r'</?(table|tr|td|th|thead|tbody)[^>]*>', ' ', t[p['id']])) for p in P}); out[k + extra] = {q['id']: [i for i, _ in b.search(q['question'], 10)] for p in P for q in p['questions']}
    for extra in ('', ' + title'): h = [out[k + extra][q['id']] for p in P for q in p['questions']]; ids = [p['id'] for p in P for _ in p['questions']]; print(k + extra, 'first', sum(a[:1] == [i] for a, i in zip(h, ids)), 'in three', sum(i in a[:3] for a, i in zip(h, ids)), 'of', len(ids))
save('search.json', out)
