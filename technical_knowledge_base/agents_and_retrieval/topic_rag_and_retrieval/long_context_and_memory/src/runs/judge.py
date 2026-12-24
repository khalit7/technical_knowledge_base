"""Part E's judge. `judge.py sheet 1`: one line for every different answer, in random order, and a blind sheet of 60 for checking by hand. `judge.py ask 1`, then `ask 2`: Claude Sonnet 5.6 marks them in lists of 40. `judge.py count`: out/memory_counts.json"""
import common as C, json, random, re, sys, os
import numpy as np, claude_needles as K
info = json.load(open(f'{C.BIG}/memory_info.json')); A = {**C.answers('M'), **(C.answers('M_notes') if os.path.exists(f'{C.BIG}/answers/M_notes.json') else {})}
HOWS = ['nothing', 'short everything', 'short pieces', 'short summaries', 'full newest', 'full pieces', 'full summaries', 'full pieces, no dates', 'full pieces, rule']
def items(part):
    """part 1: every way without notes; part 2: the notes' answers that part 1 does not hold (the notes were made later)."""
    P = f'{C.BIG}/judge_items_{part}.json'
    if os.path.exists(P): return json.load(open(P))
    one = {(x['q'], x['answer']) for x in items(1)} if part == 2 else set(); seen = {}
    for q in info:
        for h in HOWS:
            if ('summaries' in h) == (part == 2) and (q, A[f'{q}|{h}']['answer']) not in one: seen.setdefault((q, A[f'{q}|{h}']['answer']), None)
    l = [{'id': i + 2000 * (part - 1), 'q': q, 'answer': a} for i, (q, a) in enumerate(seen)]; random.Random(16 + part).shuffle(l); json.dump(l, open(P, 'w'), ensure_ascii=False); return l
SYSTEM = 'You compare answers with a reference answer.'
def sheet(l): return '\n\n'.join(f"Item {x['id']}\nQuestion: {info[x['q']]['question']}\nReference answer: {info[x['q']]['answer']}\nGiven answer: {x['answer']}" for x in l)
def ask(l): return 'For each item below, decide whether the given answer agrees with the reference answer. "yes" if it states the same fact, also in other words, or with extra detail that does not contradict it. "no" if it states something else, states several different values without saying which one holds, or says that it does not know.\nWrite one line for each item and nothing else: the item number, a space, yes or no.\n\n' + sheet(l)
if __name__ == '__main__':
    w = sys.argv[1]; part = int(sys.argv[2]) if len(sys.argv) > 2 else 0; l = items(part) if part else items(1) + items(2)
    if w == 'sheet': print(len(l), 'different answers'); print(sheet(l[:60]))
    if w == 'ask':
        out = {}
        for i in range(0, len(l), 40):
            some = l[i:i + 40]; j = K.call(ask(some), SYSTEM, note=f'judge {part} {i}'); r = dict(re.findall(r'^(\d+)[ .:]+(yes|no)', j['answer'], re.M)); assert {int(a) for a in r} == {x['id'] for x in some}, (i, len(r)); out.update(r); print(i, len(r), j['seconds'], flush=True)
        json.dump(out, open(f'{C.BIG}/judged_{part}.json', 'w'))
    if w == 'count':
        J = {**json.load(open(f'{C.BIG}/judged_1.json')), **json.load(open(f'{C.BIG}/judged_2.json'))}; ok = {(x['q'], x['answer']): J[str(x['id'])] == 'yes' for x in l}; f = lambda q, h: float(ok[(q, A[f'{q}|{h}']['answer'])]); ku = [q for q in info if info[q]['type'] == 'knowledge-update']; once = [q for q in info if q not in ku]; now = [q for q in ku if info[q]['now']]
        S = {'changed': ku, 'said once': once, 'all': list(info), 'changed, asked about now': now}; o = {'questions': {k: len(v) for k, v in S.items()}, 'right': {k: {h: int(sum(f(q, h) for q in v)) for h in HOWS} for k, v in S.items()}, 'tokens': {h: round(np.mean([A[f'{q}|{h}']['tokens'] for q in info])) for h in HOWS}, 'diff': {}}
        for a, b in (('short pieces', 'short everything'), ('short summaries', 'short everything'), ('short summaries', 'short pieces'), ('full newest', 'full pieces'), ('full summaries', 'full pieces'), ('full newest', 'full summaries')):
            for k in S: o['diff'][f'{k}: {b} minus {a}'] = C.ranges([f(q, b) - f(q, a) for q in S[k]], range(len(S[k])))
        for a, b in (('full pieces, no dates', 'full pieces'), ('full pieces', 'full pieces, rule')): o['diff'][f'changed, asked about now: {b} minus {a}'] = C.ranges([f(q, b) - f(q, a) for q in now], range(len(now)))
        o['found'] = {k: {n: {'every one': sum(set(info[q]['evidence conversations']) <= set(info[q][n]) for q in v), 'the last one': sum(info[q]['evidence conversations'][-1] in info[q][n] for q in v)} for n in ('found short', 'found full', 'in newest')} for k, v in S.items()}
        b = [q for q in now if len(set(info[q]['found full'])) == 2]; o['both versions found, asked about now'] = {'of': len(b), **{h: int(sum(f(q, h) for q in b)) for h in HOWS[5:]}, 'older one first in the list by score': sum(next(z for z in info[q]['order full'] if z[0] in info[q]['evidence conversations'])[0] == info[q]['evidence conversations'][0] for q in b)}
        C.write('memory_counts', o); print(json.dumps(o, indent=1))
