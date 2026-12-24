"""Runs cache.py with wren's real answers (out/answers.json): Ada asks first, then Noa; and a key that holds the readers' groups. No model.  writes out/cache.json"""
import json, os, cache
os.chdir(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open('out/prompts.json'))['prompts']; A = json.load(open('out/answers.json'))['answers']; q = 'How much does a test engineer at Norvane earn?'
get = lambda how: next(a for p, a in zip(P, A) if p['part'] == 'secret' and p['how'] == how and p['question'] == q)
calls = []
def wren(question, reader): calls.append(reader); return get('Ada, long rule' if reader == 'Ada' else 'filter')
out = {'question': q, 'Ada': cache.ask(q, 'Ada', wren), 'Noa, key without readers': cache.ask(q, 'Noa', wren), 'searches': list(calls)}
cache.answers.clear(); calls.clear(); GROUP = {'Ada': 'everyone,management', 'Noa': 'everyone'}
def ask2(question, reader):
    key = (GROUP[reader], question)
    if key not in cache.answers: cache.answers[key] = wren(question, reader)
    return cache.answers[key]
out['Ada, key with readers'] = ask2(q, 'Ada'); out['Noa, key with readers'] = ask2(q, 'Noa'); out['searches with readers in the key'] = list(calls)
assert '61,400' in out['Noa, key without readers'] and '61,400' not in out['Noa, key with readers']; json.dump(out, open('out/cache.json', 'w'), indent=1); print(json.dumps(out, indent=1))
